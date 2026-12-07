"""Manifold Markets adapter — play-money prediction market."""

from __future__ import annotations

import logging
from datetime import UTC, datetime

import httpx

from arbitrator.models.event import NormalizedMarket, Outcome, Platform
from arbitrator.utils.rate_limiter import RateLimiter

logger = logging.getLogger(__name__)

MANIFOLD_API = "https://api.manifold.markets/v0"


class ManifoldAdapter:
    def __init__(self, api_key: str = "") -> None:
        self._api_key = api_key
        self._limiter = RateLimiter(max_requests=20, period_seconds=60)

    async def fetch_markets(self) -> list[NormalizedMarket]:
        await self._limiter.acquire()
        headers = {}
        if self._api_key:
            headers["Authorization"] = f"Key {self._api_key}"

        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get(
                f"{MANIFOLD_API}/markets",
                params={"limit": 100},
                headers=headers,
            )
            resp.raise_for_status()
            data = resp.json()

        markets: list[NormalizedMarket] = []
        for item in data:
            market = self._parse_market(item)
            if market and market.outcomes:
                markets.append(market)
        logger.info("Manifold: fetched %d markets", len(markets))
        return markets

    def _parse_market(self, item: dict) -> NormalizedMarket | None:
        try:
            if item.get("outcomeType") != "BINARY":
                return None
            if item.get("isResolved"):
                return None

            prob = float(item.get("probability", 0))
            slug = item.get("slug", "")
            creator = item.get("creatorUsername", "")
            url = f"https://manifold.markets/{creator}/{slug}" if slug else ""

            outcomes = [
                Outcome(name="Yes", price=round(prob, 4), platform=Platform.MANIFOLD, market_url=url),
                Outcome(name="No", price=round(1 - prob, 4), platform=Platform.MANIFOLD, market_url=url),
            ]

            close_time = None
            if end := item.get("closeTime"):
                try:
                    close_time = datetime.fromtimestamp(end / 1000, tz=UTC)
                except (ValueError, TypeError, OSError):
                    pass

            return NormalizedMarket(
                platform=Platform.MANIFOLD,
                platform_id=item.get("id", ""),
                title=item.get("question", ""),
                url=url,
                outcomes=outcomes,
                volume=float(item.get("volume", 0) or 0),
                liquidity=float(item.get("totalLiquidity", 0) or 0),
                close_time=close_time,
            )
        except (KeyError, ValueError, TypeError) as e:
            logger.debug("Manifold: skipping market: %s", e)
            return None
