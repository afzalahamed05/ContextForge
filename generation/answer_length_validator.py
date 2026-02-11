import logging

logger = logging.getLogger(__name__)


def validate_answer_length(answer: str, min_words: int = 6) -> bool:
    """Return True if the answer contains at least `min_words` words."""
    try:
        if not answer:
            logger.debug("Answer length validation: empty answer")
            return False
        return len(answer.split()) >= min_words
    except Exception:
        logger.exception("Answer length validation error")
        return False
