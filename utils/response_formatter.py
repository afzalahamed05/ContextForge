from typing import Any, Iterable, Mapping


def format_sources_from_results(results: Iterable[Mapping[str, Any]]) -> list[str]:
    """
    Derive a deduplicated list of source document names from retrieval results.

    Each result is expected to have a `metadata` mapping that may include
    `doc_name` or `title`.
    """

    sources: list[str] = []
    seen: set[str] = set()

    for doc in results:
        metadata = doc.get("metadata") or {}
        name = metadata.get("doc_name") or metadata.get("title")
        if not name:
            continue
        if name in seen:
            continue
        seen.add(name)
        sources.append(str(name))

    return sources

