import asyncio
import logging
import uuid
from contextvars import ContextVar
from typing import List, Optional, Tuple

from fastapi import Depends, FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

# Lazy imports of heavy backends are done at runtime inside getters
from retrieval.hybrid.hybrid_retriever import HybridRetriever
from retrieval.rerank.reranker import Reranker
from generation.generation import Generator
from retrieval.definition_boost import boost_definition_chunks
from retrieval.context_filter import filter_relevant_chunks
from generation.grounding_validator import validate_answer_grounding
from preprocessing.query_intent import detect_definition_query
from generation.answer_structure_validator import validate_definition_structure
from generation.answer_length_validator import validate_answer_length
from generation.entity_validator import validate_entity_presence
from generation.definition_rewriter import rewrite_definition
from api.config import get_settings
from api.cache import QueryCache
from api.rate_limit import rate_limiter
from utils.logger import configure_logging
from utils.response_formatter import format_sources_from_results

# Configure logging early (safe no-op if already configured by runner)
configure_logging()

logger = logging.getLogger(__name__)

settings = get_settings()

app = FastAPI(title=settings.app_name, version=settings.app_version)

# Per-process query cache (optional, controlled via settings)
query_cache: QueryCache | None = None
if settings.enable_query_cache and settings.cache_ttl_seconds > 0:
    query_cache = QueryCache(
        ttl_seconds=settings.cache_ttl_seconds,
        max_entries=settings.cache_max_entries,
    )

# Module-level singletons (lazily initialized)
_retriever: Optional[HybridRetriever] = None
_reranker: Optional[Reranker] = None
_generator: Optional[Generator] = None

# Timeout for full query pipeline (seconds)
# Increased default because LLM generation can be slow on first load
QUERY_TIMEOUT_SECONDS = settings.query_timeout_seconds


class QueryRequest(BaseModel):
    q: str = Field(..., min_length=1, description="Query to search the knowledge base")
    top_k: int = Field(5, ge=1, le=50, description="Number of top results to retrieve")


class DocOut(BaseModel):
    text: str
    metadata: dict
    score: float
    retrieval_type: Optional[str] = None


class QueryResponse(BaseModel):
    answer: str
    sources: List[str]
    results: Optional[List[DocOut]] = None


# ----------------------
# Lazy getters
# ----------------------

def get_retriever() -> HybridRetriever:
    global _retriever
    if _retriever is None:
        # instantiate lazily; HybridRetriever itself tolerates missing artifacts
        _retriever = HybridRetriever()
    return _retriever


def get_reranker() -> Reranker:
    global _reranker
    if _reranker is None:
        _reranker = Reranker()
    return _reranker


def get_generator() -> Generator:
    global _generator
    if _generator is None:
        _generator = Generator()
    return _generator


@app.get("/health")
async def health():
    """Lightweight health check that does not load heavy models."""
    return {"status": "ok"}




def _filter_low_scoring_chunks(docs, min_score=0.3):
    """Filter out low-scoring chunks to reduce hallucination risk (Fix #4)."""
    filtered = [d for d in docs if d.get("score", 0) >= min_score]
    if not filtered:
        # Always keep at least the highest scoring result
        return docs[:1] if docs else []
    return filtered

def _enforce_rate_limit(request: Request) -> None:
    """
    Dependency to enforce a simple per-IP rate limit.
    """

    client_ip = request.client.host if request.client else "unknown"
    # Sync rate limiter; raises 429 on violation
    if not rate_limiter.allow(client_ip):
        raise HTTPException(status_code=429, detail="Too many requests")


@app.post("/query", response_model=QueryResponse)
async def query(req: QueryRequest, request: Request, _: None = Depends(_enforce_rate_limit)):
    """Run retrieval → reranking → generation pipeline with timeout and error handling."""

    q = req.q.strip()
    if not q:
        raise HTTPException(status_code=400, detail="Empty query")

    # Wrapper to run blocking pipeline in a thread
    async def run_pipeline() -> Tuple[List[dict], str]:
        # Retrieve
        retriever = get_retriever()
        if retriever is None:
            raise RuntimeError("Retrieval backend unavailable")

        docs = await asyncio.to_thread(retriever.retrieve, q, req.top_k)

        # Apply definition-boosting so definitional snippets get slightly higher scores
        try:
            docs = boost_definition_chunks(docs)
        except Exception:
            logger.exception("Definition boost failed; proceeding without boost")

        # Remove chunks that are not semantically relevant to the query
        try:
            docs = filter_relevant_chunks(q, docs, threshold=0.35)
        except Exception:
            logger.exception("Context relevance filtering failed; proceeding with unfiltered docs")

        # Filter low-scoring chunks to reduce hallucination risk
        filtered_docs = _filter_low_scoring_chunks(docs, min_score=0.25)

        # Rerank (may lazily load a model)
        reranker = get_reranker()
        ranked = await asyncio.to_thread(reranker.rerank, q, filtered_docs)

        # Detect if this is a definition query (used for additional validation)
        try:
            is_definition = detect_definition_query(q)
            logger.debug("Definition intent detected: %s for query=%s", is_definition, q)
        except Exception:
            logger.exception("Definition intent detection failed; assuming False")
            is_definition = False

        # Generate (may lazily load a model)
        generator = get_generator()
        answer = await asyncio.to_thread(generator.generate, q, ranked)

        # Validate grounding: ensure answer text appears in retrieved context
        try:
            validated = validate_answer_grounding(answer, ranked)
            answer = validated
        except Exception:
            logger.exception("Grounding validation failed; returning UNKNOWN")
            answer = "UNKNOWN"

        # Additional definition-specific validations and possible rewrite
        if is_definition and answer != "UNKNOWN":
            # Extract a simple entity string from the query
            entity = q.lower()
            for p in ["what is", "define", "meaning of", "full form of", "what does"]:
                if p in entity:
                    entity = entity.replace(p, "")
            entity = entity.strip().strip("? ")

            logger.debug("Definition pipeline: entity extracted='%s'", entity)

            # Ensure entity is present in answer; if not, rewrite
            try:
                if not validate_entity_presence(answer, entity):
                    logger.debug("Entity presence check failed; rewriting answer")
                    answer = rewrite_definition(entity, answer)

                if not validate_definition_structure(answer, entity):
                    logger.debug("Definition structure invalid; rewriting answer")
                    answer = rewrite_definition(entity, answer)

                if not validate_answer_length(answer):
                    logger.debug("Answer too short after rewrite; marking UNKNOWN")
                    answer = "UNKNOWN"
            except Exception:
                logger.exception("Definition post-processing failed; marking UNKNOWN")
                answer = "UNKNOWN"

        return ranked, answer

    cache_key = (q, req.top_k)

    try:
        # Optional in-process response cache
        if query_cache is not None:
            cached = query_cache.get(cache_key)
            if cached is not None:
                ranked, answer = cached
            else:
                ranked, answer = await asyncio.wait_for(
                    run_pipeline(), timeout=QUERY_TIMEOUT_SECONDS
                )
                query_cache.set(cache_key, (ranked, answer))
        else:
            ranked, answer = await asyncio.wait_for(
                run_pipeline(), timeout=QUERY_TIMEOUT_SECONDS
            )

        sources = format_sources_from_results(ranked)

        return QueryResponse(answer=answer, sources=sources, results=ranked)

    except asyncio.TimeoutError:
        logger.exception("Query pipeline timed out")
        raise HTTPException(status_code=504, detail="Query processing timed out")
    except RuntimeError as e:
        logger.exception("Runtime error during query: %s", e)
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.exception("Unexpected error handling query: %s", e)
        raise HTTPException(status_code=500, detail="Internal server error")

