"""Data models for positions, odds, and hedge results."""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Position:
    """A sports bet you already hold."""
    team: str               # Team/outcome you bet on
    odds: int               # American odds (e.g., -110, +150)
    stake: float            # Amount wagered
    market: str = "h2h"     # 'h2h' (moneyline) or 'spreads'
    spread_point: float = 0.0  # Only for spreads (e.g., -3.5)
    event_id: Optional[str] = None
    sport: Optional[str] = None

    @property
    def implied_probability(self) -> float:
        """Convert American odds to implied probability."""
        if self.odds < 0:
            return abs(self.odds) / (abs(self.odds) + 100)
        else:
            return 100 / (self.odds + 100)

    @property
    def potential_payout(self) -> float:
        """Total return (stake + profit) if this bet wins."""
        if self.odds < 0:
            profit = self.stake * (100 / abs(self.odds))
        else:
            profit = self.stake * (self.odds / 100)
        return self.stake + profit


@dataclass
class BookOdds:
    """Odds from a single sportsbook for the opposing outcome."""
    bookmaker: str
    odds: int               # American odds for the hedge side
    spread_point: float = 0.0

    @property
    def implied_probability(self) -> float:
        if self.odds < 0:
            return abs(self.odds) / (abs(self.odds) + 100)
        else:
            return 100 / (self.odds + 100)


@dataclass
class HedgeResult:
    """Result of a single hedge calculation."""
    bookmaker: str
    hedge_odds: int
    hedge_stake: float       # How much to bet on the hedge
    cost: float              # Net cost = hedge_stake - guaranteed_profit
    guaranteed_profit: float # Minimum profit regardless of outcome
    profit_if_original_wins: float
    profit_if_hedge_wins: float
    market_implied_cost: float  # What the "fair" hedge would cost
    edge: float              # market_implied_cost - actual cost (positive = value)

    @property
    def is_value_hedge(self) -> bool:
        """True if this hedge is cheaper than market-implied fair value."""
        return self.edge > 0


@dataclass
class HedgeComparison:
    """Comparison of hedge options across all books."""
    position: Position
    results: list[HedgeResult] = field(default_factory=list)
    market_avg_odds: Optional[float] = None
    timestamp: Optional[str] = None

    @property
    def best_hedge(self) -> Optional[HedgeResult]:
        if not self.results:
            return None
        return max(self.results, key=lambda r: r.guaranteed_profit)

    @property
    def value_hedges(self) -> list[HedgeResult]:
        """Hedges that are cheaper than market implied value."""
        return sorted([r for r in self.results if r.is_value_hedge],
                      key=lambda r: r.edge, reverse=True)
