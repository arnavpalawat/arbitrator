"""Normalized data models for prediction market events."""

from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class Platform(str, Enum):
    POLYMARKET = "polymarket"
    KALSHI = "kalshi"
    PREDICTIT = "predictit"
    MANIFOLD = "manifold"


class Outcome(BaseModel):
    """A single outcome (e.g. Yes/No) within a market."""

    name: str
    price: float = Field(ge=0.0, le=1.0)
    platform: Platform
    market_url: str = ""


class NormalizedMarket(BaseModel):
    """A single market (question) with its outcomes, from one platform."""

    platform: Platform
    platform_id: str
    title: str
    url: str = ""
    outcomes: list[Outcome] = Field(default_factory=list)
    volume: float = 0.0
    liquidity: float = 0.0
    close_time: datetime | None = None

    @property
    def yes_price(self) -> float | None:
        for o in self.outcomes:
            if o.name.lower() == "yes":
                return o.price
        return None

    @property
    def no_price(self) -> float | None:
        for o in self.outcomes:
            if o.name.lower() == "no":
                return o.price
        return None

    @property
    def overround(self) -> float:
        """Sum of all outcome prices. < 1.0 within a single market is an arb."""
        return sum(o.price for o in self.outcomes)


class NormalizedEvent(BaseModel):
    """A logical event that may exist across multiple platforms."""

    title: str
    markets: list[NormalizedMarket] = Field(default_factory=list)
    match_confidence: float = 1.0
