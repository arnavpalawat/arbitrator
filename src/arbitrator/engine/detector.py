"""Arbitrage detection algorithms."""

from arbitrator.models import ArbitrageOpportunity, NormalizedMarket


def find_arbitrage(markets: list[NormalizedMarket]) -> list[ArbitrageOpportunity]:
    """Detect arbitrage opportunities across a set of markets.

    Looks for cases where the combined implied probability of covering all
    outcomes across platforms is less than 1.0 (guaranteed profit).
    """
    raise NotImplementedError


def compute_combined_probability(markets: list[NormalizedMarket]) -> float:
    """Compute the minimum cost to cover all outcomes across the given markets.

    For each outcome, pick the cheapest price across platforms, then sum.
    A total < 1.0 indicates arbitrage.
    """
    raise NotImplementedError
