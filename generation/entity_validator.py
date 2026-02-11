import logging

logger = logging.getLogger(__name__)


def validate_entity_presence(answer: str, entity: str) -> bool:
    """Return True if the entity string appears in the answer (case-insensitive)."""
    try:
        if not answer or not entity:
            logger.debug("Entity presence validation: empty answer or entity")
            return False
        return entity.lower() in answer.lower()
    except Exception:
        logger.exception("Entity presence validation error")
        return False
