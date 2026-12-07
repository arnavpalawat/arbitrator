"""Tests for Polymarket adapter response parsing."""

from arbitrator.adapters.polymarket import PolymarketAdapter
from arbitrator.models.event import Platform


def test_parse_market_valid():
    adapter = PolymarketAdapter()
    item = {
        "id": "12345",
        "question": "Will Bitcoin reach $100k?",
        "url": "https://polymarket.com/event/btc-100k",
        "outcomePrices": '["0.65", "0.35"]',
        "outcomes": '["Yes", "No"]',
        "volume": 500000,
        "liquidity": 100000,
        "endDate": "2025-12-31T23:59:59Z",
    }
    market = adapter._parse_market(item)
    assert market is not None
    assert market.platform == Platform.POLYMARKET
    assert market.title == "Will Bitcoin reach $100k?"
    assert len(market.outcomes) == 2
    assert market.outcomes[0].name == "Yes"
    assert abs(market.outcomes[0].price - 0.65) < 0.001
    assert market.outcomes[1].name == "No"
    assert abs(market.outcomes[1].price - 0.35) < 0.001


def test_parse_market_missing_prices():
    adapter = PolymarketAdapter()
    item = {"id": "1", "question": "Test", "outcomePrices": "", "outcomes": ""}
    market = adapter._parse_market(item)
    assert market is None


def test_parse_market_list_format():
    adapter = PolymarketAdapter()
    item = {
        "id": "1",
        "question": "Test",
        "outcomePrices": [0.70, 0.30],
        "outcomes": ["Yes", "No"],
    }
    market = adapter._parse_market(item)
    assert market is not None
    assert abs(market.outcomes[0].price - 0.70) < 0.001
