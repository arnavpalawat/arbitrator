"""Tests for edge scoring."""

from arbitrator.detection.edge_scorer import rank_opportunities, score_opportunity
from arbitrator.models.event import NormalizedMarket, Outcome, Platform
from arbitrator.models.opportunity import ArbitrageOpportunity, ArbitrageType


def _make_opp(profit_pct: float, volume: float = 1000, confidence: float = 0.9) -> ArbitrageOpportunity:
    return ArbitrageOpportunity(
        arb_type=ArbitrageType.CROSS_PLATFORM,
        event_title="Test",
        best_outcomes=[
            Outcome(name="Yes", price=0.5, platform=Platform.POLYMARKET),
            Outcome(name="No", price=0.45, platform=Platform.KALSHI),
        ],
        total_cost=0.95,
        profit_pct=profit_pct,
        markets=[
            NormalizedMarket(
                platform=Platform.POLYMARKET,
                platform_id="1",
                title="Test",
                volume=volume,
            ),
        ],
        match_confidence=confidence,
    )


def test_higher_profit_scores_higher():
    high = _make_opp(profit_pct=10.0)
    low = _make_opp(profit_pct=1.0)
    assert score_opportunity(high) > score_opportunity(low)


def test_higher_volume_scores_higher():
    high = _make_opp(profit_pct=5.0, volume=1_000_000)
    low = _make_opp(profit_pct=5.0, volume=100)
    assert score_opportunity(high) > score_opportunity(low)


def test_rank_opportunities_sorts_descending():
    opps = [_make_opp(1.0), _make_opp(10.0), _make_opp(5.0)]
    ranked = rank_opportunities(opps)
    assert ranked[0].profit_pct == 10.0
    assert ranked[-1].profit_pct == 1.0
