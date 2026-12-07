#!/usr/bin/env python3
"""CLI for the sports betting hedge backtester."""

import argparse
import sys
from .config import ODDS_API_KEY
from .odds_client import OddsClient
from .models import Position
from .backtester import Backtester
from .display import print_hedge_comparison, print_backtest_summary


def parse_args():
    parser = argparse.ArgumentParser(
        description="Find the cheapest hedge to a sports betting position across all sportsbooks."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # --- Live scan ---
    live = sub.add_parser("live", help="Find the best hedge right now")
    live.add_argument("--team", required=True, help="Team you bet on")
    live.add_argument("--odds", type=int, required=True, help="American odds of your bet (e.g. -110)")
    live.add_argument("--stake", type=float, required=True, help="Your wager amount")
    live.add_argument("--sport", default="americanfootball_nfl", help="Sport key")
    live.add_argument("--market", default="h2h", choices=["h2h", "spreads"], help="Bet type")
    live.add_argument("--spread", type=float, default=0.0, help="Spread point (for spreads market)")
    live.add_argument("--api-key", default=ODDS_API_KEY, help="The Odds API key")

    # --- Backtest ---
    bt = sub.add_parser("backtest", help="Replay historical odds to find value hedge windows")
    bt.add_argument("--team", required=True, help="Team you bet on")
    bt.add_argument("--odds", type=int, required=True, help="American odds of your bet")
    bt.add_argument("--stake", type=float, required=True, help="Your wager amount")
    bt.add_argument("--sport", default="americanfootball_nfl", help="Sport key")
    bt.add_argument("--market", default="h2h", choices=["h2h", "spreads"], help="Bet type")
    bt.add_argument("--spread", type=float, default=0.0, help="Spread point")
    bt.add_argument("--start", required=True, help="Start date ISO (e.g. 2024-01-10T00:00:00Z)")
    bt.add_argument("--end", required=True, help="End date ISO")
    bt.add_argument("--interval", type=int, default=6, help="Hours between snapshots")
    bt.add_argument("--api-key", default=ODDS_API_KEY, help="The Odds API key")

    # --- List sports ---
    sub.add_parser("sports", help="List available sports")

    return parser.parse_args()


def main():
    args = parse_args()

    if args.command == "sports":
        client = OddsClient(getattr(args, "api_key", ODDS_API_KEY) or ODDS_API_KEY)
        sports = client.get_sports()
        print(f"\n{'KEY':<40} {'TITLE':<35} {'ACTIVE'}")
        print("─" * 80)
        for s in sports:
            if s.get("has_outrights"):
                continue
            print(f"{s['key']:<40} {s['title']:<35} {'✓' if s.get('active') else ''}")
        return

    api_key = args.api_key
    if not api_key:
        print("Error: Set ODDS_API_KEY env var or pass --api-key", file=sys.stderr)
        sys.exit(1)

    client = OddsClient(api_key)
    position = Position(
        team=args.team,
        odds=args.odds,
        stake=args.stake,
        market=args.market,
        spread_point=args.spread,
        sport=args.sport,
    )

    backtester = Backtester(client)

    if args.command == "live":
        comparison = backtester.scan_live(position, args.sport)
        print_hedge_comparison(comparison)
        print(f"\n  API requests remaining: {client.remaining_requests}")

    elif args.command == "backtest":
        print(f"Running backtest from {args.start} to {args.end} (every {args.interval}h)...")
        result = backtester.run(position, args.sport, args.start, args.end, args.interval)
        print_backtest_summary(result)
        print(f"\n  API requests remaining: {client.remaining_requests}")


if __name__ == "__main__":
    main()
