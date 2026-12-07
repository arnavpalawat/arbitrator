"""Edge scoring and ranking of arbitrage opportunities."""

from arbitrator.models import ArbitrageOpportunity


def score_opportunities(
    opportunities: list[ArbitrageOpportunity],
) -> list[ArbitrageOpportunity]:
    """Rank opportunities by expected value, liquidity, and time sensitivity.

    Returns the list sorted from most attractive to least.
    """
    raise NotImplementedError
