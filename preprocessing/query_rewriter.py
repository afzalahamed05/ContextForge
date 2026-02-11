"""
Query rewriting module for query enhancement.

This module provides utilities to rewrite and enhance user queries
to improve retrieval relevance by adding context and explicit requirements.
"""

import logging

logger = logging.getLogger(__name__)


def rewrite_query(query: str, add_context: bool = True) -> str:
    """Rewrite user query to improve retrieval clarity and relevance.

    This function applies rule-based and semantic enhancements to make
    queries more explicit and context-aware for better retrieval.

    Example:
        "What is RBI?" -> "What is RBI? Provide clear definition and key roles."

    Args:
        query: Original user query
        add_context: Whether to add contextual hints (default: True)

    Returns:
        Rewritten query with improved clarity and context
    """

    if not query:
        return query

    rewritten = query.strip()

    # Add explicit context for definition/explanation queries
    if add_context:
        # Pattern: "What is X?" -> add definition request
        if query.lower().startswith("what is"):
            rewritten = f"{query} Provide a clear definition and explain the key role in financial/banking context."

        # Pattern: "Who is X?" or "What are X?" -> add explanation
        elif query.lower().startswith(("who is", "what are")):
            rewritten = f"{query} Provide a thorough explanation and context."

        # Pattern: "How does X?" -> add context
        elif query.lower().startswith("how does"):
            rewritten = f"{query} Explain the process and relevant regulations."

        # Pattern: "Explain X" -> add structure
        elif query.lower().startswith("explain"):
            rewritten = f"{query} Include definition, key features, and compliance aspects."

        # Default: add general context
        elif not any(query.lower().endswith(p) for p in ["?", ".", "!"]):
            rewritten = f"{query}. Provide a comprehensive and well-sourced explanation."

    logger.debug(f"Query rewritten from: '{query[:100]}' to: '{rewritten[:150]}'")

    return rewritten
