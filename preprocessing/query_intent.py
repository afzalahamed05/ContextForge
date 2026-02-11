import logging

logger = logging.getLogger(__name__)

DEFINITION_PATTERNS = [
    "what is",
    "define",
    "meaning of",
    "full form of",
    "what does",
    "explain",
    "describe",
]


def detect_definition_query(query: str) -> bool:
    """Return True if the query appears to ask for a definition."""
    if not query:
        return False
    query_lower = query.lower()
    result = any(pattern in query_lower for pattern in DEFINITION_PATTERNS)
    logger.debug("Definition intent detection: query='%s' -> is_definition=%s", query, result)
    return result


def extract_entity_from_query(query: str) -> str:
    """Extract the entity being defined from the query.
    
    For "What is RBI?", returns "RBI".
    For "Define BSBDA account", returns "BSBDA account".
    """
    query_lower = query.lower()
    
    # Try to remove common definition prefixes
    for pattern in ["what is", "what's", "define", "meaning of", "full form of", "what does", "explain", "describe"]:
        if pattern in query_lower:
            entity = query_lower.replace(pattern, "").strip(" ?.,")
            logger.debug("Extracted entity: '%s' from query: '%s'", entity, query)
            return entity
    
    # Fallback: return original query cleaned
    return query.strip()
