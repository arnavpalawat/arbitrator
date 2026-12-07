"""Continuous monitoring loop that scans for arbitrage opportunities."""

import asyncio

from arbitrator.adapters.base import MarketAdapter
from arbitrator.alerts.notifier import Notifier
from arbitrator.config import Settings
from arbitrator.engine.detector import find_arbitrage
from arbitrator.engine.matcher import match_markets
from arbitrator.engine.scorer import score_opportunities


async def scan_loop(
    adapters: list[MarketAdapter],
    notifier: Notifier,
    settings: Settings | None = None,
) -> None:
    """Continuously fetch markets, detect arbitrage, and send alerts.

    Runs indefinitely, sleeping between cycles.
    """
    cfg = settings or Settings()

    while True:
        all_markets = []
        for adapter in adapters:
            markets = await adapter.fetch_markets()
            all_markets.extend(markets)

        events = match_markets(all_markets)

        opportunities = []
        for event in events:
            opportunities.extend(find_arbitrage(event.markets))

        ranked = score_opportunities(opportunities)

        for opp in ranked:
            if opp.profit_pct >= cfg.min_profit_pct:
                await notifier.notify(opp)

        await asyncio.sleep(cfg.poll_interval_seconds)
