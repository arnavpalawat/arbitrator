"""Alert dispatch — sends notifications when actionable edges are found."""

from arbitrator.models import ArbitrageOpportunity


class Notifier:
    """Dispatches alerts via configured channels (console, webhook, etc.)."""

    async def notify(self, opportunity: ArbitrageOpportunity) -> None:
        """Send an alert for the given opportunity."""
        print(
            f"[EDGE {opportunity.profit_pct:+.2f}%] {opportunity.event_title}"
            f" | total cost: {opportunity.total_cost:.4f}"
        )
