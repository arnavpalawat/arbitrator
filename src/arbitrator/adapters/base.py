"""Abstract base for platform adapters."""

from __future__ import annotations

from typing import Protocol

from arbitrator.models.event import NormalizedMarket


class MarketAdapter(Protocol):
    """Protocol that all platform adapters must implement."""

    async def fetch_markets(self) -> list[NormalizedMarket]:
        """Fetch and return normalized markets from this platform."""
        ...
