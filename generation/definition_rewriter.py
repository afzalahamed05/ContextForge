import logging

logger = logging.getLogger(__name__)


def rewrite_definition(entity: str, answer_fragment: str) -> str:
    """Rewrites a short fragment into a simple definitional sentence.

    Example: entity='RBI', fragment='the central bank of India' ->
    'RBI is the central bank of India.'
    """
    try:
        clean_fragment = (answer_fragment or "").strip()
        clean_fragment = clean_fragment.rstrip(".")
        rewritten = f"{entity.strip()} is {clean_fragment}."
        logger.debug("Rewrote fragment into definition: %s", rewritten)
        return rewritten
    except Exception:
        logger.exception("Definition rewrite failed")
        return answer_fragment or ""
