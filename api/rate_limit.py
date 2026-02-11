import time
from collections import defaultdict, deque
from typing import Deque, Dict


class RateLimiter:
    """Simple in-memory fixed-window rate limiter keyed by client identifier."""

    def __init__(self, max_requests: int, window_seconds: int = 60) -> None:
        self.max_requests = max_requests
        self.window = window_seconds
        self._buckets: Dict[str, Deque[float]] = defaultdict(deque)

    def allow(self, key: str) -> bool:
        now = time.time()
        bucket = self._buckets[key]

        # Drop timestamps outside the window
        while bucket and bucket[0] <= now - self.window:
            bucket.popleft()

        if len(bucket) >= self.max_requests:
            return False

        bucket.append(now)
        return True


rate_limiter = RateLimiter(max_requests=60)

