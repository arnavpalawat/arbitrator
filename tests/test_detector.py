"""Tests for arbitrage detection logic."""

import pytest

from arbitrator.engine.detector import compute_combined_probability, find_arbitrage


class TestFindArbitrage:
    def test_not_implemented(self):
        with pytest.raises(NotImplementedError):
            find_arbitrage([])


class TestComputeCombinedProbability:
    def test_not_implemented(self):
        with pytest.raises(NotImplementedError):
            compute_combined_probability([])
