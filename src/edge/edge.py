"""Edge calculation — pure functions."""
from __future__ import annotations

from edge.models import EdgeResult, FairEstimate, Market


def calculate_edge(market: Market, estimate: FairEstimate) -> EdgeResult:
    """Calculate edge between fair estimate and market price."""
    edge = estimate.probability - market.yes_price
    direction = "underpriced" if edge > 0 else "overpriced" if edge < 0 else "fair"
    return EdgeResult(
        market=market, estimate=estimate,
        edge=round(abs(edge), 4),
        direction=direction,
    )

def rank_edges(results: list[EdgeResult], min_edge: float = 0.05) -> list[EdgeResult]:
    """Rank results by edge magnitude, filtering below threshold."""
    filtered = [r for r in results if r.edge >= min_edge]
    return sorted(filtered, key=lambda r: r.edge, reverse=True)

def kelly_fraction(edge: float, odds: float, confidence: float, bankroll_fraction: float = 0.25) -> float:
    """Simplified Kelly criterion for position sizing."""
    if odds <= 0 or confidence <= 0:
        return 0.0
    kelly = (edge * confidence) / odds
    return max(0, min(kelly * bankroll_fraction, 0.1))
