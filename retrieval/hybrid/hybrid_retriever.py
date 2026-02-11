import logging
import re
from retrieval.search.retriever import Retriever
from retrieval.hybrid.bm25_index import BM25Index
from preprocessing.query_expander import expand_acronyms
from preprocessing.query_rewriter import rewrite_query

logger = logging.getLogger(__name__)


class HybridRetriever:

    def __init__(self):

        # Initialize components lazily and tolerate missing artifacts so that
        # the API can start even if indices haven't been built yet.
        try:
            self.vector = Retriever()
        except FileNotFoundError as e:
            logger.warning(f"Vector store unavailable: {e}")
            self.vector = None

        try:
            self.bm25 = BM25Index.load()
        except Exception as e:
            logger.warning(f"BM25 index unavailable: {e}")
            self.bm25 = None

        import os
        # Configurable weights (tunable via env vars)
        try:
            self.vector_weight = float(os.getenv("HYBRID_VECTOR_WEIGHT", "0.6"))
            self.bm25_weight = float(os.getenv("HYBRID_BM25_WEIGHT", "0.4"))
        except Exception:
            self.vector_weight = 0.6
            self.bm25_weight = 0.4

        # Title/heading boost keywords (extend via env if needed)
        self.heading_keywords = [
            "Reserve Bank of India",
            "About RBI",
            "Introduction",
            "Overview",
            "Summary",
        ]

    def _contains_heading(self, text: str) -> bool:
        if not text:
            return False
        t = text.lower()
        return any(k.lower() in t for k in self.heading_keywords)

    def _normalize(self, scores):
        if not scores:
            return scores
        mx = max(scores)
        mn = min(scores)
        if mx == mn:
            return [1.0] * len(scores)
        return [(s - mn) / (mx - mn) for s in scores]

    def retrieve(self, query, top_k=5):

        # PREPROCESSING PIPELINE:
        # Step 1: Acronym Expansion
        expanded_query = expand_acronyms(query)
        logger.debug(f"After acronym expansion: {expanded_query[:100]}")

        # Step 2: Query Rewriting
        rewritten_query = rewrite_query(expanded_query, add_context=True)
        logger.debug(f"After query rewriting: {rewritten_query[:150]}")

        # Step 3: Hybrid Retrieval
        vector_results = []
        bm25_results = []

        if self.vector is not None:
            try:
                vector_results = self.vector.retrieve(rewritten_query, top_k)
                logger.debug(f"Vector retrieval returned {len(vector_results)} results")
            except Exception as e:
                logger.error("Vector retrieval failed: %s", e)

        if self.bm25 is not None:
            try:
                bm25_results = self.bm25.search(rewritten_query, top_k)
                logger.debug(f"BM25 search returned {len(bm25_results)} results")
            except Exception as e:
                logger.error("BM25 search failed: %s", e)

        if not vector_results and not bm25_results:
            raise RuntimeError("No retrieval backends available. Build the indices first.")

        # Normalize scores per-backend
        vec_scores = [r.get("score", 0) for r in vector_results]
        bm25_scores = [r.get("score", 0) for r in bm25_results]

        norm_vec = self._normalize(vec_scores) if vec_scores else []
        norm_bm = self._normalize(bm25_scores) if bm25_scores else []

        # Attach normalized scores back
        for i, r in enumerate(vector_results):
            r["norm_score"] = norm_vec[i]
        for i, r in enumerate(bm25_results):
            r["norm_score"] = norm_bm[i]

        # Merge results by metadata.hash and compute combined score
        merged = {}

        def apply_heading_boost(r):
            boost = 0.0
            if self._contains_heading(r.get("text", "")):
                boost += 0.15
            # also check title in metadata if present
            title = r.get("metadata", {}).get("title") or r.get("metadata", {}).get("doc_name")
            if title and any(k.lower() in str(title).lower() for k in self.heading_keywords):
                boost += 0.15
            return boost

        # Add vector results
        for r in vector_results:
            h = r.get("metadata", {}).get("hash")
            if not h:
                continue
            base = merged.get(h, {"text": r.get("text"), "metadata": r.get("metadata"), "scores": {}})
            base["scores"]["vector"] = r.get("norm_score", 0.0)
            merged[h] = base

        # Add bm25 results
        for r in bm25_results:
            h = r.get("metadata", {}).get("hash")
            if not h:
                continue
            base = merged.get(h, {"text": r.get("text"), "metadata": r.get("metadata"), "scores": {}})
            base["scores"]["bm25"] = r.get("norm_score", 0.0)
            merged[h] = base

        # Compute combined score and apply heading boost
        final = []
        for h, item in merged.items():
            vec_s = item["scores"].get("vector", 0.0)
            bm_s = item["scores"].get("bm25", 0.0)

            combined = (vec_s * self.vector_weight) + (bm_s * self.bm25_weight)

            boost = apply_heading_boost(item)
            combined = min(1.0, combined + boost)

            final.append({
                "text": item.get("text"),
                "metadata": item.get("metadata"),
                "score": float(combined)
            })

        # Sort by combined score desc and return top_k
        final_sorted = sorted(final, key=lambda x: x.get("score", 0), reverse=True)

        logger.debug(f"Final merged retrieval: {len(final_sorted)} results")
        return final_sorted[:top_k]
