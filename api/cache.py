import time
from collections import OrderedDict
from typing import Any, Hashable, Tuple


class QueryCache:
    """
    Lightweight in-memory LRU cache for query results.

    This is process-local and intended as an optional best-effort optimisation,
    not a strong consistency mechanism.
    """

    def __init__(self, ttl_seconds: int, max_entries: int) -> None:
        self.ttl = ttl_seconds
        self.max_entries = max_entries
        self._store: OrderedDict[Hashable, Tuple[float, Any]] = OrderedDict()

    def get(self, key: Hashable):
        now = time.time()
        entry = self._store.get(key)
        if not entry:
            return None

        ts, value = entry
        if now - ts > self.ttl:
            self._store.pop(key, None)
            return None

        # LRU promotion
        self._store.move_to_end(key)
        return value

    def set(self, key: Hashable, value: Any) -> None:
        now = time.time()
        self._store[key] = (now, value)
        self._store.move_to_end(key)

        if len(self._store) > self.max_entries:
            # Evict least-recently-used
            self._store.popitem(last=False)

