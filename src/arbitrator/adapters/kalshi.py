"""Kalshi adapter — public market data API."""

from __future__ import annotations

import logging
from datetime import datetime

import httpx

from arbitrator.models.event import NormalizedMarket, Outcome, Platform
from arbitrator.utils.rate_limiter import RateLimiter

logger = logging.getLogger(__name__)

KALSHI_API = "https://api.elections.kalshi.com/trade-api/v2"


class KalshiAdapter:
    def __init__(self) -> None:
        self._limiter = RateLimiter(max_requests=10, period_seconds=60)

    async def fetch_markets(self) -> list[NormalizedMarket]:
        await self._limiter.acquire()
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get(
                f"{KALSHI_API}/markets",
                params={"limit": 100, "status": "open"},
            )
            resp.raise_for_status()
            data = resp.json()

        raw_markets = data.get("markets", [])
        markets: list[NormalizedMarket] = []
        for item in raw_markets:
            market = self._parse_market(item)
            if market and market.outcomes:
                markets.append(market)
        logger.info("Kalshi: fetched %d markets", len(markets))
        return markets

    def _parse_market(self, item: dict) -> NormalizedMarket | None:
        try:
            yes_price = float(item.get("yes_ask", 0) or 0) / 100
            no_price = float(item.get("no_ask", 0) or 0) / 100

            if yes_price <= 0 and no_price <= 0:
                yes_bid = float(item.get("yes_bid", 0) or 0) / 100
                no_bid = float(item.get("no_bid", 0) or 0) / 100
                yes_price = yes_bid if yes_bid > 0 else float(item.get("last_price", 50)) / 100
                no_price = 1.0 - yes_price if no_bid <= 0 else no_bid

            ticker = item.get("ticker", "")
            url = f"https://kalshi.com/markets/{ticker}"

            outcomes = [
                Outcome(name="Yes", price=yes_price, platform=Platform.KALSHI, market_url=url),
                Outcome(name="No", price=no_price, platform=Platform.KALSHI, market_url=url),
            ]

            close_time = None
            if end := item.get("close_time"):
                try:
                    close_time = datetime.fromisoformat(end)
                except (ValueError, TypeError):
                    pass

            return NormalizedMarket(
                platform=Platform.KALSHI,
                platform_id=ticker,
                title=item.get("title", ""),
                url=url,
                outcomes=outcomes,
                volume=float(item.get("volume", 0) or 0),
                liquidity=float(item.get("open_interest", 0) or 0),
                close_time=close_time,
            )
        except (KeyError, ValueError, TypeError) as e:
            logger.debug("Kalshi: skipping market: %s", e)
            return None
