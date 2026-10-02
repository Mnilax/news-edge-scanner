"""Data models for markets and estimates."""
from __future__ import annotations

from pydantic import BaseModel, Field


class Market(BaseModel):
    id: str
    question: str
    yes_price: float = Field(ge=0, le=1, allow_inf_nan=False)
    volume: float = Field(default=0, ge=0, allow_inf_nan=False)
    close_date: str = ""
    url: str = ""
    source: str = ""
    category: str = ""

class FairEstimate(BaseModel):
    probability: float = Field(ge=0, le=1)
    confidence: float = Field(ge=0, le=1)
    reasoning: str = ""
    key_evidence: list[str] = []

class EdgeResult(BaseModel):
    market: Market
    estimate: FairEstimate
    edge: float = 0
    direction: str = ""  # "underpriced" or "overpriced"
