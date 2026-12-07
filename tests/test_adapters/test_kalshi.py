"""Tests for Kalshi adapter response parsing."""

from arbitrator.adapters.kalshi import KalshiAdapter
from arbitrator.models.event import Platform


def test_parse_market_valid():
    adapter = KalshiAdapter()
    item = {
        "ticker": "BTC-100K",
        "title": "Will Bitcoin reach $100k?",
        "yes_ask": 65,
        "no_ask": 38,
        "volume": 10000,
        "open_interest": 5000,
        "close_time": "2025-12-31T23:59:59Z",
    }
    market = adapter._parse_market(item)
    assert market is not None
    assert market.platform == Platform.KALSHI
    assert abs(market.outcomes[0].price - 0.65) < 0.001
    assert abs(market.outcomes[1].price - 0.38) < 0.001


def test_parse_market_fallback_to_last_price():
    adapter = KalshiAdapter()
    item = {
        "ticker": "TEST",
        "title": "Test market",
        "yes_ask": 0,
        "no_ask": 0,
        "yes_bid": 0,
        "no_bid": 0,
        "last_price": 60,
    }
    market = adapter._parse_market(item)
    assert market is not None
    assert abs(market.outcomes[0].price - 0.60) < 0.001
