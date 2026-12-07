"""Tests for data models."""

from arbitrator.models import NormalizedMarket, Outcome, Platform


class TestOutcome:
    def test_create_outcome(self):
        outcome = Outcome(name="Yes", price=0.65, platform=Platform.POLYMARKET)
        assert outcome.price == 0.65
        assert outcome.platform == Platform.POLYMARKET


class TestNormalizedMarket:
    def test_overround(self):
        market = NormalizedMarket(
            platform=Platform.KALSHI,
            platform_id="test-1",
            title="Will it rain tomorrow?",
            outcomes=[
                Outcome(name="Yes", price=0.55, platform=Platform.KALSHI),
                Outcome(name="No", price=0.50, platform=Platform.KALSHI),
            ],
        )
        assert market.overround == 1.05

    def test_yes_no_prices(self):
        market = NormalizedMarket(
            platform=Platform.KALSHI,
            platform_id="test-2",
            title="Test?",
            outcomes=[
                Outcome(name="Yes", price=0.60, platform=Platform.KALSHI),
                Outcome(name="No", price=0.45, platform=Platform.KALSHI),
            ],
        )
        assert market.yes_price == 0.60
        assert market.no_price == 0.45
