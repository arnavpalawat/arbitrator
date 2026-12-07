"""Core hedge math — finds the cheapest hedge across sportsbooks."""

from .models import Position, BookOdds, HedgeResult, HedgeComparison


def american_to_decimal(odds: int) -> float:
    """Convert American odds to decimal odds."""
    if odds < 0:
        return 1 + (100 / abs(odds))
    else:
        return 1 + (odds / 100)


def calculate_hedge_stake(position: Position, hedge_odds: int) -> float:
    """Calculate how much to wager on the hedge to guarantee equal payout.

    We want: position.potential_payout == hedge_payout
    hedge_payout = hedge_stake * decimal_hedge_odds
    So: hedge_stake = position.potential_payout / decimal_hedge_odds
    """
    decimal_odds = american_to_decimal(hedge_odds)
    return position.potential_payout / decimal_odds


def calculate_hedge(position: Position, book: BookOdds) -> HedgeResult:
    """Calculate the full hedge result for a single bookmaker."""
    hedge_stake = calculate_hedge_stake(position, book.odds)
    hedge_decimal = american_to_decimal(book.odds)
    hedge_payout = hedge_stake * hedge_decimal

    # If original bet wins: gain position payout, lose hedge stake
    profit_if_original_wins = position.potential_payout - position.stake - hedge_stake
    # If hedge wins: gain hedge payout, lose original stake
    profit_if_hedge_wins = hedge_payout - position.stake - hedge_stake
    # Guaranteed profit is the minimum of the two
    guaranteed_profit = min(profit_if_original_wins, profit_if_hedge_wins)

    # Cost of the hedge = total amount at risk beyond original stake
    cost = hedge_stake

    # Market-implied "fair" cost: what the hedge would cost at no-vig fair odds
    # Fair probability of hedge side = 1 - position implied prob (before vig)
    fair_hedge_prob = 1 - position.implied_probability
    # Fair decimal odds for hedge side
    if fair_hedge_prob > 0:
        fair_decimal = 1 / fair_hedge_prob
        fair_hedge_stake = position.potential_payout / fair_decimal
    else:
        fair_hedge_stake = hedge_stake

    edge = fair_hedge_stake - hedge_stake  # positive = you're getting a deal

    return HedgeResult(
        bookmaker=book.bookmaker,
        hedge_odds=book.odds,
        hedge_stake=round(hedge_stake, 2),
        cost=round(cost, 2),
        guaranteed_profit=round(guaranteed_profit, 2),
        profit_if_original_wins=round(profit_if_original_wins, 2),
        profit_if_hedge_wins=round(profit_if_hedge_wins, 2),
        market_implied_cost=round(fair_hedge_stake, 2),
        edge=round(edge, 2),
    )


def find_best_hedges(position: Position, book_odds: list[BookOdds]) -> HedgeComparison:
    """Compare hedge options across all books and rank them."""
    results = [calculate_hedge(position, book) for book in book_odds]
    results.sort(key=lambda r: r.guaranteed_profit, reverse=True)

    # Average odds across books for reference
    if book_odds:
        avg_decimal = sum(american_to_decimal(b.odds) for b in book_odds) / len(book_odds)
        market_avg_odds = avg_decimal
    else:
        market_avg_odds = None

    return HedgeComparison(
        position=position,
        results=results,
        market_avg_odds=market_avg_odds,
    )
