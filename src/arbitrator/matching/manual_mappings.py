"""Curated manual mappings of equivalent events across platforms.

Each key is a canonical event name, and the value is a dict mapping Platform -> platform_id.
"""

from __future__ import annotations

from arbitrator.models.event import Platform

# Maps canonical event name -> {Platform: platform_id}
# These are examples — real mappings should be curated over time.
MANUAL_MAPPINGS: dict[str, dict[Platform, str]] = {
    # Example:
    # "Trump wins 2028 presidential election": {
    #     Platform.POLYMARKET: "0x...",
    #     Platform.KALSHI: "PRES-2028-TRUMP",
    # },
}
