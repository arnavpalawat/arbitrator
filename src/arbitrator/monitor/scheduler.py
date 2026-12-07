"""Rate-limit-aware scheduling per platform."""

from __future__ import annotations

import asyncio
import logging

from arbitrator.adapters.base import MarketAdapter
from arbitrator.models.event import NormalizedMarket

logger = logging.getLogger(__name__)


async def fetch_with_retry(
    adapter: MarketAdapter,
    name: str,
    max_retries: int = 2,
) -> list[NormalizedMarket]:
    """Fetch markets from an adapter with retry on failure."""
    for attempt in range(max_retries + 1):
        try:
            return await adapter.fetch_markets()
        except (OSError, ValueError, RuntimeError) as e:
            if attempt < max_retries:
                wait = 2 ** (attempt + 1)
                logger.warning("%s: attempt %d failed (%s), retrying in %ds", name, attempt + 1, e, wait)
                await asyncio.sleep(wait)
            else:
                logger.error("%s: all %d attempts failed: %s", name, max_retries + 1, e)
                return []
