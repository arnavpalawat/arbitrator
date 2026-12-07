"""Pretty-print hedge comparisons and backtest results."""

from .models import HedgeComparison, HedgeResult, Position


def format_odds(odds: int) -> str:
    return f"{odds:+d}" if odds != 0 else "EVEN"


def print_position(pos: Position):
    print(f"\n{'─'*60}")
    print(f"YOUR POSITION: {pos.team} @ {format_odds(pos.odds)}")
    print(f"  Stake: ${pos.stake:.2f}")
    print(f"  Potential payout: ${pos.potential_payout:.2f}")
    print(f"  Implied prob: {pos.implied_probability:.1%}")
    if pos.market == "spreads":
        print(f"  Spread: {pos.spread_point:+.1f}")
    print(f"{'─'*60}")


def print_hedge_comparison(comp: HedgeComparison):
    print_position(comp.position)

    if not comp.results:
        print("  No hedge options found.")
        return

    print(f"\n{'BOOK':<20} {'ODDS':>8} {'STAKE':>10} {'PROFIT':>10} {'EDGE':>8} {'VALUE':>6}")
    print(f"{'─'*62}")

    for r in comp.results:
        value_flag = " ✓" if r.is_value_hedge else ""
        print(f"{r.bookmaker:<20} {format_odds(r.hedge_odds):>8} ${r.hedge_stake:>8.2f} "
              f"${r.guaranteed_profit:>8.2f} ${r.edge:>6.2f}{value_flag}")

    best = comp.best_hedge
    if best:
        print(f"\n  BEST HEDGE: {best.bookmaker} @ {format_odds(best.hedge_odds)}")
        print(f"  Hedge stake: ${best.hedge_stake:.2f}")
        print(f"  Guaranteed profit: ${best.guaranteed_profit:.2f}")
        print(f"  If original wins: ${best.profit_if_original_wins:.2f}")
        print(f"  If hedge wins: ${best.profit_if_hedge_wins:.2f}")

    value = comp.value_hedges
    if value:
        print(f"\n  VALUE HEDGES (cheaper than market):")
        for v in value:
            print(f"    {v.bookmaker}: ${v.edge:.2f} edge (saves ${v.edge:.2f} vs fair value)")


def print_backtest_summary(result):
    print(result.summary())
