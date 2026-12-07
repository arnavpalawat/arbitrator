"""Rich console output for arbitrage opportunities."""

from __future__ import annotations

from rich.console import Console
from rich.table import Table

from arbitrator.models.opportunity import ArbitrageOpportunity


class ConsoleAlertSink:
    def __init__(self) -> None:
        self.console = Console()

    def emit(self, opportunities: list[ArbitrageOpportunity]) -> None:
        if not opportunities:
            self.console.print("[dim]No arbitrage opportunities found.[/dim]")
            return

        table = Table(
            title="Arbitrage Opportunities",
            show_lines=True,
            title_style="bold cyan",
        )
        table.add_column("Score", style="bold yellow", width=6, justify="right")
        table.add_column("Type", width=8)
        table.add_column("Event", style="bold", max_width=50)
        table.add_column("Profit %", style="bold green", width=10, justify="right")
        table.add_column("Cost", width=8, justify="right")
        table.add_column("Best Outcomes", max_width=60)
        table.add_column("Confidence", width=10, justify="right")

        for opp in opportunities:
            outcomes_str = " + ".join(
                f"{o.name}@{o.price:.2f} ({o.platform.value})" for o in opp.best_outcomes
            )
            arb_type = "Cross" if opp.arb_type.value == "cross_platform" else "Intra"
            confidence = f"{opp.match_confidence:.0%}" if opp.arb_type.value == "cross_platform" else "-"

            table.add_row(
                f"{opp.edge_score:.0f}",
                arb_type,
                opp.event_title[:50],
                f"{opp.profit_pct:.2f}%",
                f"${opp.total_cost:.4f}",
                outcomes_str,
                confidence,
            )

        self.console.print(table)
        self.console.print(f"[dim]Found {len(opportunities)} opportunities[/dim]")
