"""Tests for arbitrage detection math and logic."""

from arbitrator.detection.arbitrage import detect_cross_platform_arbs, detect_intra_market_arbs
from arbitrator.models.event import NormalizedEvent, NormalizedMarket, Outcome, Platform
from arbitrator.models.opportunity import ArbitrageType
from arbitrator.utils.math import arbitrage_profit, best_prices_across_markets, overround


# --- Math utility tests ---


def test_arbitrage_profit_positive():
    """Sum < 1.0 should yield positive profit."""
    prices = [0.45, 0.50]  # total 0.95
    profit = arbitrage_profit(prices)
    assert profit > 0
    assert abs(profit - 5.263) < 0.01  # (1 - 0.95) / 0.95 * 100 ≈ 5.26%


def test_arbitrage_profit_no_arb():
    """Sum >= 1.0 should yield zero profit."""
    assert arbitrage_profit([0.55, 0.50]) == 0.0
    assert arbitrage_profit([0.50, 0.50]) == 0.0


def test_arbitrage_profit_edge_cases():
    assert arbitrage_profit([]) == 0.0
    assert arbitrage_profit([0.0, 0.0]) == 0.0


def test_overround():
    assert overround([0.55, 0.50]) == 1.05
    assert overround([0.45, 0.50]) == 0.95


def test_best_prices_across_markets():
    prices = {"yes": [0.55, 0.60, 0.50], "no": [0.45, 0.40, 0.48]}
    best = best_prices_across_markets(prices)
    assert best["yes"] == 0.50
    assert best["no"] == 0.40


# --- Intra-market arb detection ---


def _make_market(
    platform: Platform, title: str, yes: float, no: float, pid: str = "1"
) -> NormalizedMarket:
    return NormalizedMarket(
        platform=platform,
        platform_id=pid,
        title=title,
        outcomes=[
            Outcome(name="Yes", price=yes, platform=platform),
            Outcome(name="No", price=no, platform=platform),
        ],
    )


def test_detect_intra_market_arb():
    market = _make_market(Platform.POLYMARKET, "Test Event", 0.45, 0.50)
    opps = detect_intra_market_arbs([market])
    assert len(opps) == 1
    assert opps[0].arb_type == ArbitrageType.INTRA_MARKET
    assert opps[0].profit_pct > 0


def test_no_intra_market_arb():
    market = _make_market(Platform.POLYMARKET, "Test Event", 0.55, 0.50)
    opps = detect_intra_market_arbs([market])
    assert len(opps) == 0


# --- Cross-platform arb detection ---


def test_detect_cross_platform_arb():
    poly_market = _make_market(Platform.POLYMARKET, "Will X happen?", 0.55, 0.50, "pm1")
    kalshi_market = _make_market(Platform.KALSHI, "Will X happen?", 0.60, 0.40, "k1")

    event = NormalizedEvent(
        title="Will X happen?",
        markets=[poly_market, kalshi_market],
        match_confidence=0.95,
    )
    opps = detect_cross_platform_arbs([event])
    assert len(opps) == 1
    opp = opps[0]
    assert opp.arb_type == ArbitrageType.CROSS_PLATFORM
    # Best yes = 0.55 (poly), best no = 0.40 (kalshi), total = 0.95
    assert abs(opp.total_cost - 0.95) < 0.001
    assert opp.profit_pct > 5.0


def test_no_cross_platform_arb():
    poly_market = _make_market(Platform.POLYMARKET, "Event", 0.55, 0.50, "pm1")
    kalshi_market = _make_market(Platform.KALSHI, "Event", 0.52, 0.52, "k1")

    event = NormalizedEvent(
        title="Event",
        markets=[poly_market, kalshi_market],
        match_confidence=0.9,
    )
    opps = detect_cross_platform_arbs([event])
    assert len(opps) == 0
