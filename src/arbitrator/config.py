"""Application configuration via pydantic-settings."""

from __future__ import annotations

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    model_config = {"env_prefix": "ARB_"}

    poll_interval_seconds: float = 60.0
    match_threshold: float = 0.85
    min_profit_pct: float = 0.5
    manifold_api_key: str = ""
    log_level: str = "INFO"


settings = Settings()
