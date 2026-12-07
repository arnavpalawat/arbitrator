"""Tests for event matching engine."""

from arbitrator.matching.engine import match_markets
from arbitrator.matching.normalizer import normalize_title
from arbitrator.models.event import NormalizedMarket, Outcome, Platform


# --- Normalizer tests ---


def test_normalize_removes_prefix():
    assert normalize_title("Will Biden win?") == "biden win"


def test_normalize_removes_filler():
    assert normalize_title("The price of oil") == "price oil"


def test_normalize_strips_punctuation():
    assert normalize_title("Who wins the election?") == "who wins election"


def test_normalize_collapse_whitespace():
    assert normalize_title("  too   many   spaces  ") == "too many spaces"


# --- Matching engine tests ---


def _make_market(platform: Platform, title: str, pid: str = "1") -> NormalizedMarket:
    return NormalizedMarket(
        platform=platform,
        platform_id=pid,
        title=title,
        outcomes=[
            Outcome(name="Yes", price=0.5, platform=platform),
            Outcome(name="No", price=0.5, platform=platform),
        ],
    )


def test_exact_match_across_platforms():
    markets = {
        Platform.POLYMARKET: [_make_market(Platform.POLYMARKET, "Will Bitcoin reach $100k?", "pm1")],
        Platform.KALSHI: [_make_market(Platform.KALSHI, "Will Bitcoin reach $100k?", "k1")],
    }
    events = match_markets(markets, threshold=0.85)
    assert len(events) >= 1
    matched = [e for e in events if len(e.markets) >= 2]
    assert len(matched) == 1


def test_fuzzy_match_similar_titles():
    markets = {
        Platform.POLYMARKET: [
            _make_market(Platform.POLYMARKET, "Will Bitcoin reach $100k by end of 2025?", "pm1")
        ],
        Platform.KALSHI: [
            _make_market(Platform.KALSHI, "Bitcoin to reach $100k by end of 2025", "k1")
        ],
    }
    events = match_markets(markets, threshold=0.80)
    matched = [e for e in events if len(e.markets) >= 2]
    assert len(matched) == 1


def test_no_match_different_events():
    markets = {
        Platform.POLYMARKET: [_make_market(Platform.POLYMARKET, "Will it rain tomorrow?", "pm1")],
        Platform.KALSHI: [_make_market(Platform.KALSHI, "Federal Reserve rate decision", "k1")],
    }
    events = match_markets(markets, threshold=0.85)
    matched = [e for e in events if len(e.markets) >= 2]
    assert len(matched) == 0


def test_no_match_same_platform():
    """Markets from the same platform should not match with each other."""
    markets = {
        Platform.POLYMARKET: [
            _make_market(Platform.POLYMARKET, "Event A", "pm1"),
            _make_market(Platform.POLYMARKET, "Event A", "pm2"),
        ],
    }
    events = match_markets(markets, threshold=0.85)
    matched = [e for e in events if len(e.markets) >= 2]
    assert len(matched) == 0
