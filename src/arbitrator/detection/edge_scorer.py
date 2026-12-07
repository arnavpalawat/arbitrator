"""Edge scoring — rank arbitrage opportunities by composite score (0-100)."""

from __future__ import annotations

from datetime import UTC, datetime

from arbitrator.models.opportunity import ArbitrageOpportunity


def score_opportunity(opp: ArbitrageOpportunity) -> float:
    """Calculate a composite edge score (0-100) for an opportunity.

    Components:
    - Profit % (0-40 pts): Higher profit = higher score
    - Liquidity (0-30 pts): Higher volume/liquidity = higher score
    - Time to expiry (0-15 pts): More time = higher score (more time to execute)
    - Match confidence (0-15 pts): Higher confidence = higher score
    """
    score = 0.0

    # Profit % component (0-40): cap at 20% profit for max score
    profit_score = min(opp.profit_pct / 20.0, 1.0) * 40
    score += profit_score

    # Liquidity component (0-30): based on total volume across markets
    total_volume = sum(m.volume for m in opp.markets)
    total_liquidity = sum(m.liquidity for m in opp.markets)
    combined = total_volume + total_liquidity
    # Log scale: $10k = ~15pts, $100k = ~22pts, $1M+ = 30pts
    if combined > 0:
        import math

        liquidity_score = min(math.log10(max(combined, 1)) / 6.0, 1.0) * 30
    else:
        liquidity_score = 0
    score += liquidity_score

    # Time to expiry component (0-15): prefer markets with >7 days
    time_scores: list[float] = []
    now = datetime.now(UTC)
    for market in opp.markets:
        if market.close_time:
            days_left = (market.close_time - now).total_seconds() / 86400
            time_scores.append(min(days_left / 30.0, 1.0) * 15)
    if time_scores:
        score += min(time_scores)  # Use the shortest time (bottleneck)
    else:
        score += 7.5  # Unknown expiry gets half credit

    # Match confidence component (0-15)
    score += opp.match_confidence * 15

    return round(score, 1)


def rank_opportunities(
    opps: list[ArbitrageOpportunity],
) -> list[ArbitrageOpportunity]:
    """Score and sort opportunities by edge score (descending)."""
    for opp in opps:
        opp.edge_score = score_opportunity(opp)
    return sorted(opps, key=lambda o: o.edge_score, reverse=True)
