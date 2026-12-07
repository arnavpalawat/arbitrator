"""Alert sink protocol."""

from __future__ import annotations

from typing import Protocol

from arbitrator.models.opportunity import ArbitrageOpportunity


class AlertSink(Protocol):
    """Protocol for alert outputs."""

    def emit(self, opportunities: list[ArbitrageOpportunity]) -> None:
        """Emit a batch of opportunities."""
        ...
