import logging

logger = logging.getLogger(__name__)


def validate_definition_structure(answer: str, entity: str) -> bool:
    """Check that the answer contains a definition-style phrase for the entity.

    Returns True if a known definitional pattern appears in the answer.
    """
    try:
        answer_lower = (answer or "").lower()
        entity_lower = (entity or "").lower()

        if not answer_lower or not entity_lower:
            logger.debug("Definition structure validation: empty answer or entity")
            return False

        structure_patterns = [
            f"{entity_lower} is",
            f"{entity_lower} refers to",
            f"{entity_lower} means",
            f"{entity_lower} is the",
        ]

        valid = any(pattern in answer_lower for pattern in structure_patterns)
        if not valid:
            logger.debug("Definition structure validation failed for entity=%s", entity)
        return valid

    except Exception:
        logger.exception("Definition structure validation error")
        return False
