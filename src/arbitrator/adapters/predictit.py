"""PredictIt adapter — single-endpoint public API."""

from __future__ import annotations

import logging
from datetime import datetime

import httpx

from arbitrator.models.event import NormalizedMarket, Outcome, Platform
from arbitrator.utils.rate_limiter import RateLimiter

logger = logging.getLogger(__name__)

PREDICTIT_API = "https://www.predictit.org/api/marketdata/all/"


class PredictItAdapter:
    def __init__(self) -> None:
        self._limiter = RateLimiter(max_requests=5, period_seconds=60)

    async def fetch_markets(self) -> list[NormalizedMarket]:
        await self._limiter.acquire()
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get(PREDICTIT_API)
            resp.raise_for_status()
            data = resp.json()

        markets: list[NormalizedMarket] = []
        for pi_market in data.get("markets", []):
            for contract in pi_market.get("contracts", []):
                market = self._parse_contract(pi_market, contract)
                if market and market.outcomes:
                    markets.append(market)
        logger.info("PredictIt: fetched %d markets", len(markets))
        return markets

    def _parse_contract(self, pi_market: dict, contract: dict) -> NormalizedMarket | None:
        try:
            yes_price = float(contract.get("bestBuyYesCost") or contract.get("lastTradePrice") or 0)
            no_price = float(contract.get("bestBuyNoCost") or 0)
            if no_price <= 0:
                no_price = round(1.0 - yes_price, 4) if yes_price > 0 else 0

            if yes_price <= 0 and no_price <= 0:
                return None

            url = pi_market.get("url", "")
            outcomes = [
                Outcome(name="Yes", price=yes_price, platform=Platform.PREDICTIT, market_url=url),
                Outcome(name="No", price=no_price, platform=Platform.PREDICTIT, market_url=url),
            ]

            close_time = None
            if end := contract.get("dateEnd"):
                try:
                    close_time = datetime.fromisoformat(end)
                except (ValueError, TypeError):
                    pass

            return NormalizedMarket(
                platform=Platform.PREDICTIT,
                platform_id=str(contract.get("id", "")),
                title=contract.get("name", pi_market.get("name", "")),
                url=url,
                outcomes=outcomes,
                volume=0.0,
                liquidity=0.0,
                close_time=close_time,
            )
        except (KeyError, ValueError, TypeError) as e:
            logger.debug("PredictIt: skipping contract: %s", e)
            return None
