"""Math utilities for prediction market calculations."""

from __future__ import annotations


def implied_probability(price: float) -> float:
    """Convert a market price to implied probability."""
    return max(0.0, min(1.0, price))


def overround(prices: list[float]) -> float:
    """Calculate the overround (sum of implied probabilities) for a set of prices."""
    return sum(prices)


def arbitrage_profit(prices: list[float]) -> float:
    """Calculate the profit percentage from an arbitrage opportunity.

    If prices sum to less than 1.0, there's an arbitrage.
    Returns profit as a percentage (e.g. 5.26 for 5.26% profit).
    Returns 0.0 if no arbitrage exists.
    """
    total = sum(prices)
    if total >= 1.0 or total <= 0.0:
        return 0.0
    return ((1.0 - total) / total) * 100


def best_prices_across_markets(
    outcome_prices: dict[str, list[float]],
) -> dict[str, float]:
    """For each outcome, find the cheapest price across all platforms.

    Args:
        outcome_prices: mapping of outcome name -> list of prices from different platforms

    Returns:
        mapping of outcome name -> best (lowest) price
    """
    return {name: min(prices) for name, prices in outcome_prices.items() if prices}
