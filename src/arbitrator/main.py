"""CLI entrypoint for Arbitrator."""

from __future__ import annotations

import asyncio
import logging
import sys

from rich.console import Console

from arbitrator.adapters.kalshi import KalshiAdapter
from arbitrator.adapters.polymarket import PolymarketAdapter
from arbitrator.config import settings
from arbitrator.monitor.loop import monitor_loop, run_scan


def _setup_logging() -> None:
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )


async def run() -> None:
    """Main async entrypoint — runs a single scan or continuous monitoring."""
    _setup_logging()
    console = Console()
    console.print("[bold cyan]Arbitrator[/bold cyan] — Prediction Market Arbitrage Finder")
    console.print()

    adapters = {
        "polymarket": PolymarketAdapter(),
        "kalshi": KalshiAdapter(),
    }

    # Single scan mode by default; pass --monitor for continuous
    if "--monitor" in sys.argv:
        await monitor_loop(adapters)
    else:
        await run_scan(adapters)


def main() -> None:
    """Synchronous CLI entrypoint."""
    asyncio.run(run())


if __name__ == "__main__":
    main()
