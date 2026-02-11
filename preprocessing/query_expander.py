"""
Preprocessing module for query expansion.

This module provides utilities to expand acronyms and enhance queries
before they are sent to the retrieval system.
"""

import re
import logging

logger = logging.getLogger(__name__)

# Financial and compliance acronym mapping
ACRONYM_MAP = {
    "RBI": "Reserve Bank of India",
    "GST": "Goods and Services Tax",
    "BSBDA": "Basic Savings Bank Deposit Account",
    "KYC": "Know Your Customer",
    "AML": "Anti-Money Laundering",
    "PACS": "Primary Agricultural Cooperative Society",
    "NEFT": "National Electronic Funds Transfer",
    "RTGS": "Real Time Gross Settlement",
    "UPI": "Unified Payments Interface",
    "PPI": "Prepaid Payment Instrument",
    "CIF": "Customer Information File",
    "LCR": "Liquidity Coverage Ratio",
}


def expand_acronyms(query: str) -> str:
    """Expand known financial and compliance acronyms in a query.

    Example:
        "What is RBI?" -> "What is RBI (Reserve Bank of India)?"

    Args:
        query: Original user query string

    Returns:
        Query with acronyms expanded inline
    """

    if not query:
        return query

    expanded = query
    found_acronyms = []

    for acronym, expansion in ACRONYM_MAP.items():
        # word-boundary, case-insensitive match
        pattern = rf"\b{re.escape(acronym)}\b"
        if re.search(pattern, expanded, flags=re.IGNORECASE):
            found_acronyms.append(acronym)
            # Replace with acronym + expansion
            expanded = re.sub(
                pattern,
                f"{acronym} ({expansion})",
                expanded,
                flags=re.IGNORECASE
            )

    if found_acronyms:
        logger.debug(f"Expanded acronyms: {found_acronyms} in query: {query[:100]}")

    return expanded
