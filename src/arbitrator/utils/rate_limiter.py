"""Per-platform rate limiting."""

from __future__ import annotations

import asyncio
import time


class RateLimiter:
    """Token-bucket rate limiter."""

    def __init__(self, max_requests: int, period_seconds: float) -> None:
        self._max = max_requests
        self._period = period_seconds
        self._tokens = max_requests
        self._last_refill = time.monotonic()
        self._lock = asyncio.Lock()

    async def acquire(self) -> None:
        async with self._lock:
            now = time.monotonic()
            elapsed = now - self._last_refill
            self._tokens = min(self._max, self._tokens + elapsed * (self._max / self._period))
            self._last_refill = now

            if self._tokens < 1:
                wait = (1 - self._tokens) * (self._period / self._max)
                await asyncio.sleep(wait)
                self._tokens = 0
            else:
                self._tokens -= 1
