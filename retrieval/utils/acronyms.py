import re

# Simple acronym expansion dictionary. Extend as needed.
ACRONYMS = {
    "RBI": "Reserve Bank of India",
    "GST": "Goods and Services Tax",
}


def expand_query(query: str) -> str:
    """Expand known acronyms in the query by appending expansions.

    For example: "What is RBI?" -> "What is RBI? RBI stands for Reserve Bank of India. Provide definition and role."
    """

    additions = []

    for a, expansion in ACRONYMS.items():
        # word-boundary, case-insensitive match
        if re.search(rf"\b{re.escape(a)}\b", query, flags=re.IGNORECASE):
            additions.append(f"{a} stands for {expansion}. Provide definition and role.")

    if additions:
        return query.strip() + " " + " ".join(additions)

    return query
