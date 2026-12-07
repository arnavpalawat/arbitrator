"""Backtester — replay historical odds to find when value hedges existed."""

from datetime import datetime, timedelta
from typing import Optional
from .odds_client import OddsClient
from .models import Position, HedgeComparison
from .hedge_calculator import find_best_hedges
from .odds_parser import extract_hedge_odds, find_event_for_position


class BacktestResult:
    def __init__(self, position: Position):
        self.position = position
        self.snapshots: list[dict] = []  # {timestamp, comparison: HedgeComparison}

    def add_snapshot(self, timestamp: str, comparison: HedgeComparison):
        comparison.timestamp = timestamp
        self.snapshots.append({"timestamp": timestamp, "comparison": comparison})

    @property
    def best_ever_hedge(self) -> Optional[dict]:
        """Find the single best hedge opportunity across all time snapshots."""
        best = None
        for snap in self.snapshots:
            comp = snap["comparison"]
            if comp.best_hedge and (best is None or comp.best_hedge.guaranteed_profit > best["hedge"].guaranteed_profit):
                best = {"timestamp": snap["timestamp"], "hedge": comp.best_hedge}
        return best

    @property
    def value_hedge_windows(self) -> list[dict]:
        """Time windows where a value hedge (edge > 0) was available."""
        windows = []
        for snap in self.snapshots:
            comp = snap["comparison"]
            value = comp.value_hedges
            if value:
                windows.append({
                    "timestamp": snap["timestamp"],
                    "best_edge": value[0].edge,
                    "best_book": value[0].bookmaker,
                    "hedge_odds": value[0].hedge_odds,
                    "guaranteed_profit": value[0].guaranteed_profit,
                })
        return windows

    def summary(self) -> str:
        lines = []
        lines.append(f"=== Backtest: {self.position.team} @ {self.position.odds} (${self.position.stake}) ===")
        lines.append(f"Snapshots analyzed: {len(self.snapshots)}")

        value_windows = self.value_hedge_windows
        lines.append(f"Value hedge opportunities found: {len(value_windows)}")

        best = self.best_ever_hedge
        if best:
            h = best["hedge"]
            lines.append(f"\nBest hedge ever:")
            lines.append(f"  Time: {best['timestamp']}")
            lines.append(f"  Book: {h.bookmaker}")
            lines.append(f"  Odds: {h.hedge_odds:+d}")
            lines.append(f"  Stake: ${h.hedge_stake:.2f}")
            lines.append(f"  Guaranteed profit: ${h.guaranteed_profit:.2f}")
            lines.append(f"  Edge vs fair value: ${h.edge:.2f}")

        if value_windows:
            lines.append(f"\nValue hedge windows:")
            for w in value_windows[:10]:
                lines.append(f"  {w['timestamp']} | {w['best_book']} @ {w['hedge_odds']:+d} | edge ${w['best_edge']:.2f} | profit ${w['guaranteed_profit']:.2f}")

        return "\n".join(lines)


class Backtester:
    def __init__(self, client: OddsClient):
        self.client = client

    def run(
        self,
        position: Position,
        sport: str,
        start_date: str,
        end_date: str,
        interval_hours: int = 6,
    ) -> BacktestResult:
        """Replay historical odds snapshots and evaluate hedge opportunities.

        Args:
            position: Your existing bet
            sport: Sport key (e.g. 'americanfootball_nfl')
            start_date: ISO format start (e.g. '2024-01-10T00:00:00Z')
            end_date: ISO format end
            interval_hours: Hours between snapshots
        """
        result = BacktestResult(position)
        current = datetime.fromisoformat(start_date.replace("Z", "+00:00"))
        end = datetime.fromisoformat(end_date.replace("Z", "+00:00"))

        while current <= end:
            timestamp = current.strftime("%Y-%m-%dT%H:%M:%SZ")
            try:
                data = self.client.get_historical_odds(sport, timestamp)
                events = data.get("data", [])
                event = find_event_for_position(position, events)
                if event:
                    book_odds = extract_hedge_odds(position, event)
                    if book_odds:
                        comparison = find_best_hedges(position, book_odds)
                        result.add_snapshot(data.get("timestamp", timestamp), comparison)
            except Exception as e:
                print(f"  Snapshot {timestamp}: {e}")

            current += timedelta(hours=interval_hours)

        return result

    def scan_live(self, position: Position, sport: str) -> HedgeComparison:
        """Find the best hedge right now across all books."""
        events = self.client.get_live_odds(sport)
        event = find_event_for_position(position, events)
        if not event:
            raise ValueError(f"No matching event found for {position.team}")
        book_odds = extract_hedge_odds(position, event)
        if not book_odds:
            raise ValueError(f"No opposing odds found for {position.team}")
        return find_best_hedges(position, book_odds)
