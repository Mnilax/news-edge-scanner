"""CLI for news-edge-scanner."""
from __future__ import annotations
import typer
from rich.console import Console
from rich.table import Table
from edge.models import Market, FairEstimate
from edge.edge import calculate_edge, rank_edges

app = typer.Typer(help="AI News-to-Edge Scanner")
console = Console()

@app.command()
def scan(category: str = typer.Option("ai", "--category", "-c"),
         min_edge: float = typer.Option(0.05, "--min-edge"),
         dry_run: bool = typer.Option(False, "--dry-run")):
    """Scan markets for edge opportunities."""
    console.print(f"[bold]Scanning {category} markets (min edge: {min_edge})[/bold]")
    if dry_run:
        console.print("[yellow]Dry run — using sample data[/yellow]")
        _demo_output(min_edge)
    else:
        console.print("[yellow]Set API keys in .env for live scanning[/yellow]")

def _demo_output(min_edge: float):
    samples = [
        (Market(id="m1", question="Will GPT-5 be released by Dec 2026?", yes_price=0.72, source="kalshi", url="https://kalshi.com"),
         FairEstimate(probability=0.85, confidence=0.7, reasoning="Strong signals from OpenAI")),
        (Market(id="m2", question="EU AI Act enforcement starts 2026?", yes_price=0.90, source="polymarket", url="https://polymarket.com"),
         FairEstimate(probability=0.88, confidence=0.8, reasoning="Already scheduled")),
    ]
    results = [calculate_edge(m, e) for m, e in samples]
    ranked = rank_edges(results, min_edge)
    table = Table(title="Edge Opportunities")
    table.add_column("Market"); table.add_column("Price", justify="center"); table.add_column("Fair P", justify="center")
    table.add_column("Edge", justify="center", style="bold"); table.add_column("Dir"); table.add_column("Conf", justify="center")
    for r in ranked:
        color = "green" if r.direction == "underpriced" else "red"
        table.add_row(r.market.question[:50], f"{r.market.yes_price:.0%}", f"{r.estimate.probability:.0%}",
            f"[{color}]{r.edge:.1%}[/{color}]", r.direction, f"{r.estimate.confidence:.0%}")
    console.print(table)

def main(): app()
if __name__ == "__main__": main()
