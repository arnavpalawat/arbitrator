"""Async polling loop for continuous monitoring."""

from __future__ import annotations

import asyncio
import logging

from arbitrator.adapters.base import MarketAdapter
from arbitrator.alerts.console import ConsoleAlertSink
from arbitrator.config import settings
from arbitrator.detection.arbitrage import detect_cross_platform_arbs, detect_intra_market_arbs
from arbitrator.detection.edge_scorer import rank_opportunities
from arbitrator.matching.engine import match_markets
from arbitrator.models.event import NormalizedMarket, Platform
from arbitrator.monitor.scheduler import fetch_with_retry

logger = logging.getLogger(__name__)


async def run_scan(
    adapters: dict[str, MarketAdapter],
) -> None:
    """Run a single scan cycle across all platforms."""
    alert_sink = ConsoleAlertSink()

    # Fetch from all platforms concurrently
    tasks = {
        name: asyncio.create_task(fetch_with_retry(adapter, name))
        for name, adapter in adapters.items()
    }

    markets_by_platform: dict[Platform, list[NormalizedMarket]] = {}
    all_markets: list[NormalizedMarket] = []

    for name, task in tasks.items():
        markets = await task
        if markets:
            platform = markets[0].platform
            markets_by_platform[platform] = markets
            all_markets.extend(markets)

    total = sum(len(m) for m in markets_by_platform.values())
    logger.info("Fetched %d markets from %d platforms", total, len(markets_by_platform))

    # Detect intra-market arbs
    intra_opps = detect_intra_market_arbs(all_markets)

    # Match events across platforms and detect cross-platform arbs
    cross_opps = []
    if len(markets_by_platform) >= 2:
        matched_events = match_markets(markets_by_platform)
        logger.info("Matched %d cross-platform events", len(matched_events))
        cross_opps = detect_cross_platform_arbs(matched_events)

    # Combine, score, and rank
    all_opps = intra_opps + cross_opps
    if settings.min_profit_pct > 0:
        all_opps = [o for o in all_opps if o.profit_pct >= settings.min_profit_pct]

    ranked = rank_opportunities(all_opps)
    alert_sink.emit(ranked)


async def monitor_loop(
    adapters: dict[str, MarketAdapter],
) -> None:
    """Continuously scan for arbitrage opportunities."""
    logger.info("Starting monitor loop (interval: %ss)", settings.poll_interval_seconds)
    while True:
        try:
            await run_scan(adapters)
        except Exception:
            logger.exception("Error during scan cycle")
        await asyncio.sleep(settings.poll_interval_seconds)
