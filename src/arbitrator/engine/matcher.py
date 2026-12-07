"""Cross-platform event matching.

Different platforms may list the same real-world event under different names
or IDs. This module matches equivalent markets across platforms so that
arbitrage detection can compare prices for the same underlying event.
"""

from arbitrator.models import NormalizedEvent, NormalizedMarket


def match_markets(markets: list[NormalizedMarket]) -> list[NormalizedEvent]:
    """Group markets that refer to the same underlying event.

    Returns a list of NormalizedEvents, where each contains markets from
    different platforms that represent the same event.
    """
    raise NotImplementedError
