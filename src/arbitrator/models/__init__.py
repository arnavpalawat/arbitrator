"""Data models for prediction market events and arbitrage opportunities."""

from arbitrator.models.event import NormalizedEvent, NormalizedMarket, Outcome, Platform
from arbitrator.models.opportunity import ArbitrageOpportunity, ArbitrageType

__all__ = [
    "ArbitrageOpportunity",
    "ArbitrageType",
    "NormalizedEvent",
    "NormalizedMarket",
    "Outcome",
    "Platform",
]
