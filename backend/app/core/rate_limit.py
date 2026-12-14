"""Small in-process sliding-window limiter for expensive AI calls.

No Redis is used; each backend process keeps its own counters.
"""

import time
from collections import defaultdict, deque


class SlidingWindowRateLimiter:
    def __init__(self, max_requests: int, window_seconds: float) -> None:
        self.max_requests = max(1, max_requests)
        self.window_seconds = max(1.0, window_seconds)
        self._events: dict[str, deque[float]] = defaultdict(deque)

    def allow(self, key: str) -> bool:
        now = time.monotonic()
        events = self._events[key]

        while events and now - events[0] >= self.window_seconds:
            events.popleft()

        if len(events) >= self.max_requests:
            return False

        events.append(now)
        return True
