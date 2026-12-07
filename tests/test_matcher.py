"""Tests for cross-platform event matching."""

import pytest

from arbitrator.engine.matcher import match_markets


class TestMatchMarkets:
    def test_not_implemented(self):
        with pytest.raises(NotImplementedError):
            match_markets([])
