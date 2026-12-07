"""Client for The Odds API — fetches live and historical odds."""

import requests
from datetime import datetime
from typing import Optional
from .config import ODDS_API_KEY, ODDS_API_BASE, DEFAULT_REGIONS, DEFAULT_MARKETS, DEFAULT_ODDS_FORMAT


class OddsClient:
    def __init__(self, api_key: str = ODDS_API_KEY):
        if not api_key:
            raise ValueError("ODDS_API_KEY not set. Export it or pass it directly.")
        self.api_key = api_key
        self.base = ODDS_API_BASE
        self.remaining_requests = None

    def _get(self, path: str, params: dict = None) -> dict:
        params = params or {}
        params["apiKey"] = self.api_key
        resp = requests.get(f"{self.base}{path}", params=params)
        self.remaining_requests = resp.headers.get("x-requests-remaining")
        resp.raise_for_status()
        return resp.json()

    def get_sports(self) -> list[dict]:
        """List all available sports."""
        return self._get("/sports")

    def get_live_odds(
        self,
        sport: str,
        regions: str = DEFAULT_REGIONS,
        markets: str = DEFAULT_MARKETS,
        odds_format: str = DEFAULT_ODDS_FORMAT,
    ) -> list[dict]:
        """Get current odds for upcoming games across all books."""
        return self._get(f"/sports/{sport}/odds", {
            "regions": regions,
            "markets": markets,
            "oddsFormat": odds_format,
        })

    def get_historical_odds(
        self,
        sport: str,
        date: str,
        regions: str = DEFAULT_REGIONS,
        markets: str = DEFAULT_MARKETS,
        odds_format: str = DEFAULT_ODDS_FORMAT,
    ) -> dict:
        """Get odds snapshot at a specific ISO timestamp (e.g. '2024-01-15T00:00:00Z').
        Returns {timestamp, previous_timestamp, next_timestamp, data: [...]}
        Note: Historical endpoints require a paid plan.
        """
        return self._get(f"/sports/{sport}/odds-history", {
            "regions": regions,
            "markets": markets,
            "oddsFormat": odds_format,
            "date": date,
        })

    def get_scores(self, sport: str, days_from: int = 3) -> list[dict]:
        """Get recent scores/results for backtesting settlement."""
        return self._get(f"/sports/{sport}/scores", {
            "daysFrom": days_from,
        })
