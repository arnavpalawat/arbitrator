"""Arbitrage detection — cross-platform and intra-market."""

from __future__ import annotations

import logging
from collections import defaultdict

from arbitrator.models.event import NormalizedEvent, NormalizedMarket, Outcome, Platform
from arbitrator.models.opportunity import ArbitrageOpportunity, ArbitrageType
from arbitrator.utils.math import arbitrage_profit

logger = logging.getLogger(__name__)


def detect_intra_market_arbs(
    markets: list[NormalizedMarket],
) -> list[ArbitrageOpportunity]:
    """Find arbitrage within a single market (overround < 1.0)."""
    opps: list[ArbitrageOpportunity] = []
    for market in markets:
        if len(market.outcomes) < 2:
            continue
        total = market.overround
        if total < 1.0 and total > 0:
            profit = arbitrage_profit([o.price for o in market.outcomes])
            if profit > 0:
                opps.append(
                    ArbitrageOpportunity(
                        arb_type=ArbitrageType.INTRA_MARKET,
                        event_title=market.title,
                        best_outcomes=list(market.outcomes),
                        total_cost=total,
                        profit_pct=profit,
                        markets=[market],
                    )
                )
    return opps


def detect_cross_platform_arbs(
    events: list[NormalizedEvent],
) -> list[ArbitrageOpportunity]:
    """Find arbitrage across platforms for matched events."""
    opps: list[ArbitrageOpportunity] = []

    for event in events:
        if len(event.markets) < 2:
            continue

        # Collect the best (cheapest) price for each outcome across platforms
        outcome_prices: dict[str, list[tuple[float, Outcome]]] = defaultdict(list)
        for market in event.markets:
            for outcome in market.outcomes:
                outcome_prices[outcome.name.lower()].append((outcome.price, outcome))

        if not outcome_prices:
            continue

        # For binary markets: find cheapest Yes and cheapest No
        best_outcomes: list[Outcome] = []
        best_prices: list[float] = []
        for name, price_list in outcome_prices.items():
            cheapest_price, cheapest_outcome = min(price_list, key=lambda x: x[0])
            best_outcomes.append(cheapest_outcome)
            best_prices.append(cheapest_price)

        total_cost = sum(best_prices)
        profit = arbitrage_profit(best_prices)

        if profit > 0:
            # Verify outcomes come from different platforms
            platforms = {o.platform for o in best_outcomes}
            if len(platforms) >= 2:
                opps.append(
                    ArbitrageOpportunity(
                        arb_type=ArbitrageType.CROSS_PLATFORM,
                        event_title=event.title,
                        best_outcomes=best_outcomes,
                        total_cost=total_cost,
                        profit_pct=profit,
                        markets=event.markets,
                        match_confidence=event.match_confidence,
                    )
                )

    return opps
