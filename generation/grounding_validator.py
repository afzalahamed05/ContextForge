import logging

logger = logging.getLogger(__name__)


def validate_answer_grounding(answer, docs):
    """Validate that the `answer` text appears (case-insensitive) in the combined docs.

    If the answer text is present in the retrieved context, return the original
    `answer`. Otherwise return the string "UNKNOWN".
    """
    try:
        combined_context = " ".join(doc.get("text", "") for doc in docs).lower()
        answer_text = (answer or "").strip().lower()

        if not answer_text:
            logger.debug("Grounding validator: empty answer received")
            return "UNKNOWN"

        if answer_text in combined_context:
            return answer

        logger.debug("Grounding validator: answer not found in context; returning UNKNOWN")
        return "UNKNOWN"

    except Exception:
        logger.exception("Grounding validation failed unexpectedly")
        return "UNKNOWN"
