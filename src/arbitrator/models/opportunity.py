"""Models for arbitrage opportunities."""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field

from arbitrator.models.event import NormalizedMarket, Outcome


class ArbitrageType(str, Enum):
    CROSS_PLATFORM = "cross_platform"
    INTRA_MARKET = "intra_market"


class ArbitrageOpportunity(BaseModel):
    """A detected arbitrage or edge opportunity."""

    arb_type: ArbitrageType
    event_title: str
    best_outcomes: list[Outcome] = Field(default_factory=list)
    total_cost: float
    profit_pct: float
    edge_score: float = 0.0
    markets: list[NormalizedMarket] = Field(default_factory=list)
    match_confidence: float = 1.0
