"""In-memory sliding-window rate limiter with an injectable clock."""

from __future__ import annotations

import time
from collections import deque
from collections.abc import Callable

GLOBAL_KEY = "*"


class SlidingWindowLimiter:
    """Allows at most ``limit`` hits per key within any ``window_s`` span."""

    def __init__(
        self,
        limit: int,
        window_s: float,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._limit = limit
        self._window_s = window_s
        self._clock = clock
        self._hits: dict[str, deque[float]] = {}

    def allow(self, key: str) -> bool:
        """Record a hit for ``key`` if under the limit; return whether it was allowed."""
        now = self._clock()
        cutoff = now - self._window_s
        hits = self._hits.get(key)
        if hits is None:
            self._sweep(cutoff)
            hits = self._hits[key] = deque()
        while hits and hits[0] <= cutoff:
            hits.popleft()
        if len(hits) >= self._limit:
            return False
        hits.append(now)
        return True

    def _sweep(self, cutoff: float) -> None:
        """Drop keys with no hits left in the window so memory stays bounded."""
        stale = [key for key, hits in self._hits.items() if not hits or hits[-1] <= cutoff]
        for key in stale:
            del self._hits[key]


class RequestRateLimiter:
    """Per-client-IP limit combined with a global limit."""

    def __init__(
        self,
        per_ip_max: int,
        global_max: int,
        window_s: float,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._per_ip = SlidingWindowLimiter(per_ip_max, window_s, clock)
        self._global = SlidingWindowLimiter(global_max, window_s, clock)

    def allow(self, client_ip: str) -> bool:
        # Check the client first so one noisy IP cannot use up the global budget
        # with requests that are rejected anyway.
        return self._per_ip.allow(client_ip) and self._global.allow(GLOBAL_KEY)
