"""Platform adapters for fetching prediction market data."""

from arbitrator.adapters.base import MarketAdapter
from arbitrator.adapters.kalshi import KalshiAdapter
from arbitrator.adapters.manifold import ManifoldAdapter
from arbitrator.adapters.polymarket import PolymarketAdapter
from arbitrator.adapters.predictit import PredictItAdapter

__all__ = [
    "KalshiAdapter",
    "ManifoldAdapter",
    "MarketAdapter",
    "PolymarketAdapter",
    "PredictItAdapter",
]
