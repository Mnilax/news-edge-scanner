"""CLI for news-edge-scanner."""
from __future__ import annotations

import asyncio
import os
import re

import typer
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table

from edge.edge import calculate_edge, rank_edges
from edge.estimator import estimate_probability
from edge.markets import kalshi, polymarket
from edge.models import FairEstimate, Market
from edge.news import fetch_news

app = typer.Typer(help="AI News-to-Edge Scanner")
console = Console()

@app.callback()
def commands():
    """Scan public market data with sourced news and configured LLM estimates."""


async def _fetch_live_markets(category: str, limit: int) -> list[Market]:
    results = await asyncio.gather(kalshi.fetch_markets(category=category, limit=limit),
                                   polymarket.fetch_markets(category=category, limit=limit),
                                   return_exceptions=True)
    markets = []
    for name, result in zip(("Kalshi", "Polymarket"), results):
        if isinstance(result, Exception):
            console.print(f"{name} unavailable: {result}", markup=False)
        else:
            markets.extend(result)
    if all(isinstance(result, Exception) for result in results):
        raise RuntimeError("all market sources failed")
    pattern = r"\b(ai|artificial intelligence|gpt\w*|claude|gemini|llama|openai|anthropic)\b" if category.lower() == "ai" else re.escape(category)
    return [market for market in markets if category.lower() == "all" or re.search(pattern, market.question, re.IGNORECASE)][:limit]

@app.command()
def scan(category: str = typer.Option("ai", "--category", "-c"),
         min_edge: float = typer.Option(0.05, "--min-edge", min=0, max=1),
         dry_run: bool = typer.Option(False, "--dry-run"),
         limit: int = typer.Option(10, "--limit", min=1, max=100)):
    """Scan markets for edge opportunities."""
    console.print(f"[bold]Scanning {category} markets (min edge: {min_edge})[/bold]")
    if dry_run:
        console.print("[yellow]Dry run — using sample data[/yellow]")
        _demo_output(min_edge)
    else:
        load_dotenv()
        if not all(os.getenv(key, "").strip() for key in ("ANTHROPIC_API_KEY", "BRAVE_SEARCH_API_KEY")):
            console.print("[red]ANTHROPIC_API_KEY and BRAVE_SEARCH_API_KEY are required for live scanning[/red]")
            raise typer.Exit(1)
        try:
            markets = asyncio.run(_fetch_live_markets(category, limit))
            results = []
            for market in markets:
                news = fetch_news(market.question)
                estimate = estimate_probability(market.question, news)
                results.append(calculate_edge(market, estimate))
            _render_results(results, min_edge)
            if not markets:
                console.print("No matching markets in the bounded source pages.")
        except Exception as error:  # noqa: BLE001 - CLI boundary reports provider and SDK failures.
            console.print(f"Scan failed: {error}", markup=False)
            raise typer.Exit(1)

def _demo_output(min_edge: float):
    samples = [
        (Market(id="m1", question="Will GPT-5 be released by Dec 2026?", yes_price=0.72, source="kalshi", url="https://kalshi.com"),
         FairEstimate(probability=0.85, confidence=0.7, reasoning="Strong signals from OpenAI")),
        (Market(id="m2", question="EU AI Act enforcement starts 2026?", yes_price=0.90, source="polymarket", url="https://polymarket.com"),
         FairEstimate(probability=0.88, confidence=0.8, reasoning="Already scheduled")),
    ]
    results = [calculate_edge(m, e) for m, e in samples]
    _render_results(results, min_edge)


def _render_results(results, min_edge):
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
