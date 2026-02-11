import logging

logger = logging.getLogger(__name__)

DEFINITION_PATTERNS = [
    "is a",
    "refers to",
    "defined as",
    "means",
    "is the",
]


def boost_definition_chunks(docs):
    """Add a small score boost to documents that contain definitional language.

    The function mutates `docs` in-place by adding to the `score` field and
    returns the docs sorted by the updated score (descending).
    """
    if not docs:
        return docs

    for doc in docs:
        text_lower = doc.get("text", "").lower()

        boost = 0.0
        for pattern in DEFINITION_PATTERNS:
            if pattern in text_lower:
                boost += 0.2

        doc["score"] = float(doc.get("score", 0.0)) + boost

    logger.debug("Definition boost applied; returning %d docs", len(docs))

    return sorted(docs, key=lambda x: x.get("score", 0), reverse=True)
