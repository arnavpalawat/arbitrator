"""Polymarket adapter — Gamma API for event data."""

from __future__ import annotations

import json
import logging
from datetime import datetime

import httpx

from arbitrator.models.event import NormalizedMarket, Outcome, Platform
from arbitrator.utils.rate_limiter import RateLimiter

logger = logging.getLogger(__name__)

GAMMA_API = "https://gamma-api.polymarket.com"


class PolymarketAdapter:
    def __init__(self) -> None:
        self._limiter = RateLimiter(max_requests=10, period_seconds=60)

    async def fetch_markets(self) -> list[NormalizedMarket]:
        await self._limiter.acquire()
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get(
                f"{GAMMA_API}/markets",
                params={"limit": 100, "active": "true", "closed": "false"},
            )
            resp.raise_for_status()
            data = resp.json()

        markets: list[NormalizedMarket] = []
        for item in data:
            market = self._parse_market(item)
            if market and market.outcomes:
                markets.append(market)
        logger.info("Polymarket: fetched %d markets", len(markets))
        return markets

    def _parse_market(self, item: dict) -> NormalizedMarket | None:
        try:
            outcomes: list[Outcome] = []
            outcome_prices = item.get("outcomePrices", "")
            outcome_names = item.get("outcomes", "")

            if isinstance(outcome_prices, str) and outcome_prices:
                prices = json.loads(outcome_prices)
                names = json.loads(outcome_names) if isinstance(outcome_names, str) else outcome_names
            elif isinstance(outcome_prices, list):
                prices = outcome_prices
                names = outcome_names if isinstance(outcome_names, list) else []
            else:
                return None

            for name, price in zip(names, prices):
                outcomes.append(
                    Outcome(
                        name=str(name),
                        price=float(price),
                        platform=Platform.POLYMARKET,
                        market_url=item.get("url", ""),
                    )
                )

            close_time = None
            if end := item.get("endDate"):
                try:
                    close_time = datetime.fromisoformat(end)
                except (ValueError, TypeError):
                    pass

            return NormalizedMarket(
                platform=Platform.POLYMARKET,
                platform_id=str(item.get("id", "")),
                title=item.get("question", item.get("title", "")),
                url=item.get("url", ""),
                outcomes=outcomes,
                volume=float(item.get("volume", 0) or 0),
                liquidity=float(item.get("liquidity", 0) or 0),
                close_time=close_time,
            )
        except (KeyError, ValueError, TypeError) as e:
            logger.debug("Polymarket: skipping market: %s", e)
            return None
