"""Tests for edge scoring logic."""

import pytest

from arbitrator.engine.scorer import score_opportunities


class TestScoreOpportunities:
    def test_not_implemented(self):
        with pytest.raises(NotImplementedError):
            score_opportunities([])
