"""Tests for edge calculation — pure functions."""
from edge.models import Market, FairEstimate
from edge.edge import calculate_edge, rank_edges, kelly_fraction

def test_calculate_edge_underpriced():
    m = Market(id="1", question="Q?", yes_price=0.60)
    e = FairEstimate(probability=0.75, confidence=0.8, reasoning="test")
    r = calculate_edge(m, e)
    assert r.direction == "underpriced"
    assert abs(r.edge - 0.15) < 0.001

def test_calculate_edge_overpriced():
    m = Market(id="1", question="Q?", yes_price=0.80)
    e = FairEstimate(probability=0.60, confidence=0.7, reasoning="test")
    r = calculate_edge(m, e)
    assert r.direction == "overpriced"
    assert abs(r.edge - 0.20) < 0.001

def test_rank_edges_filters():
    results = [
        calculate_edge(Market(id="1", question="A?", yes_price=0.50), FairEstimate(probability=0.52, confidence=0.5, reasoning="")),
        calculate_edge(Market(id="2", question="B?", yes_price=0.50), FairEstimate(probability=0.70, confidence=0.8, reasoning="")),
        calculate_edge(Market(id="3", question="C?", yes_price=0.50), FairEstimate(probability=0.60, confidence=0.6, reasoning="")),
    ]
    ranked = rank_edges(results, min_edge=0.05)
    assert len(ranked) == 2  # first one has edge 0.02, filtered out
    assert ranked[0].market.id == "2"

def test_kelly_fraction():
    k = kelly_fraction(edge=0.1, odds=2.0, confidence=0.8)
    assert 0 < k <= 0.1
    k0 = kelly_fraction(edge=0, odds=2.0, confidence=0.8)
    assert k0 == 0

def test_zero_edge():
    m = Market(id="1", question="Q?", yes_price=0.50)
    e = FairEstimate(probability=0.50, confidence=0.5, reasoning="")
    r = calculate_edge(m, e)
    assert r.edge == 0.0
