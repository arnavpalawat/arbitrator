"""Tests for hedge calculation math."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from hedger.hedge_calculator import (
    american_to_decimal,
    calculate_hedge,
    find_best_hedges,
)
from hedger.models import BookOdds, Position


def test_american_to_decimal():
    assert american_to_decimal(-110) == 1 + 100/110  # ~1.909
    assert american_to_decimal(+150) == 2.5
    assert american_to_decimal(-200) == 1.5
    assert american_to_decimal(+100) == 2.0


def test_position_implied_probability():
    pos = Position(team="Chiefs", odds=-110, stake=100)
    assert abs(pos.implied_probability - 0.5238) < 0.001

    pos2 = Position(team="Bills", odds=+150, stake=100)
    assert abs(pos2.implied_probability - 0.4) < 0.001


def test_position_potential_payout():
    pos = Position(team="Chiefs", odds=-110, stake=110)
    # At -110, $110 bet wins $100 profit
    assert abs(pos.potential_payout - 210.0) < 0.01

    pos2 = Position(team="Bills", odds=+150, stake=100)
    # At +150, $100 bet wins $150 profit
    assert abs(pos2.potential_payout - 250.0) < 0.01


def test_calculate_hedge_equal_payout():
    """Hedge should equalize payouts across outcomes."""
    pos = Position(team="Chiefs", odds=-110, stake=110)
    book = BookOdds(bookmaker="fanduel", odds=+100)

    result = calculate_hedge(pos, book)
    # Hedge at +100 (decimal 2.0): stake = 210 / 2.0 = 105
    assert abs(result.hedge_stake - 105.0) < 0.01
    # Both outcomes should yield similar profit
    assert abs(result.profit_if_original_wins - result.profit_if_hedge_wins) < 0.01


def test_value_hedge_detection():
    """A hedge at better-than-fair odds should have positive edge."""
    pos = Position(team="Chiefs", odds=-150, stake=150)
    # Fair hedge prob = 1 - 150/250 = 0.4, fair decimal = 2.5, fair American = +150
    # If we find +170, that's better than fair
    book = BookOdds(bookmaker="draftkings", odds=+170)
    result = calculate_hedge(pos, book)
    assert result.edge > 0
    assert result.is_value_hedge


def test_find_best_hedges_ranking():
    pos = Position(team="Chiefs", odds=-110, stake=100)
    books = [
        BookOdds(bookmaker="fanduel", odds=-105),
        BookOdds(bookmaker="draftkings", odds=+100),
        BookOdds(bookmaker="betmgm", odds=-115),
    ]
    comp = find_best_hedges(pos, books)
    # DraftKings at +100 should be the best (highest decimal odds for hedge)
    assert comp.best_hedge.bookmaker == "draftkings"
    assert len(comp.results) == 3


def test_guaranteed_profit_positive_arb():
    """When both sides combine to < 100% implied prob, guaranteed profit should be positive."""
    # Position at +110, hedge available at +110 — both imply ~47.6%, total ~95.2%
    pos = Position(team="TeamA", odds=+110, stake=100)
    book = BookOdds(bookmaker="bookX", odds=+110)
    result = calculate_hedge(pos, book)
    assert result.guaranteed_profit > 0, f"Expected positive arb profit, got {result.guaranteed_profit}"


if __name__ == "__main__":
    test_american_to_decimal()
    test_position_implied_probability()
    test_position_potential_payout()
    test_calculate_hedge_equal_payout()
    test_value_hedge_detection()
    test_find_best_hedges_ranking()
    test_guaranteed_profit_positive_arb()
    print("All tests passed!")
