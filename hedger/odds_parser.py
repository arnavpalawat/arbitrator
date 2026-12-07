"""Parse raw API responses into BookOdds for hedge comparison."""

from .models import Position, BookOdds


def find_opposing_outcome(position: Position, event: dict) -> str:
    """Given a position on one team, find the opposing team name."""
    home = event.get("home_team", "")
    away = event.get("away_team", "")
    # Match position team to home or away, return the other
    if _fuzzy_match(position.team, home):
        return away
    elif _fuzzy_match(position.team, away):
        return home
    # Fallback: try matching within outcome names
    return ""


def _fuzzy_match(query: str, target: str) -> bool:
    """Case-insensitive substring match."""
    return query.lower().strip() in target.lower().strip() or target.lower().strip() in query.lower().strip()


def extract_hedge_odds(position: Position, event: dict) -> list[BookOdds]:
    """Extract opposing side odds from all bookmakers for an event.

    For moneyline (h2h): find the opposing team's odds at each book.
    For spreads: find the opposing team's spread odds at each book.
    """
    opposing_team = find_opposing_outcome(position, event)
    if not opposing_team:
        return []

    book_odds = []
    for bookmaker in event.get("bookmakers", []):
        for market in bookmaker.get("markets", []):
            if market["key"] != position.market:
                continue
            for outcome in market.get("outcomes", []):
                if _fuzzy_match(opposing_team, outcome.get("name", "")):
                    odds = outcome.get("price", 0)
                    point = outcome.get("point", 0.0)
                    if position.market == "spreads" and position.spread_point != 0:
                        # For spreads, the opposing side should have the opposite point
                        if abs(point + position.spread_point) > 0.5:
                            continue
                    book_odds.append(BookOdds(
                        bookmaker=bookmaker["key"],
                        odds=odds,
                        spread_point=point or 0.0,
                    ))
    return book_odds


def find_event_for_position(position: Position, events: list[dict]) -> dict | None:
    """Find the matching event from API data for a given position."""
    for event in events:
        home = event.get("home_team", "")
        away = event.get("away_team", "")
        if _fuzzy_match(position.team, home) or _fuzzy_match(position.team, away):
            if position.event_id and event.get("id") != position.event_id:
                continue
            return event
    return None
