from sentence_transformers import SentenceTransformer
import numpy as np
import logging

logger = logging.getLogger(__name__)

# Use a shared lightweight model; loaded at import time for simplicity
_MODEL = SentenceTransformer("all-MiniLM-L6-v2")


def filter_relevant_chunks(query, docs, threshold=0.35):
    """Return only docs whose cosine similarity with the query exceeds `threshold`.

    Each kept doc will gain a `relevance_score` key with the similarity value.
    """
    if not docs:
        return []

    try:
        query_emb = _MODEL.encode(query, convert_to_numpy=True)
    except Exception:
        logger.exception("Failed to encode query for context filtering")
        return docs

    filtered = []

    for doc in docs:
        try:
            chunk_text = doc.get("text", "")
            chunk_emb = _MODEL.encode(chunk_text, convert_to_numpy=True)

            score = np.dot(query_emb, chunk_emb) / (
                np.linalg.norm(query_emb) * np.linalg.norm(chunk_emb)
            )

        except Exception:
            logger.exception("Failed to compute embedding similarity for a chunk")
            score = 0.0

        if score >= threshold:
            doc["relevance_score"] = float(score)
            filtered.append(doc)

    logger.debug("Context filter: kept %d/%d chunks (threshold=%.2f)", len(filtered), len(docs), threshold)
    # If filter removes everything, keep highest scoring original doc to avoid empty context
    if not filtered and docs:
        best = max(docs, key=lambda d: d.get("score", 0))
        best["relevance_score"] = best.get("score", 0)
        logger.debug("Context filter: no docs passed threshold; keeping best-scoring doc")
        return [best]

    return filtered
