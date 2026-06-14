"""Data models for markets and estimates."""
from __future__ import annotations
from pydantic import BaseModel, Field
from datetime import datetime

class Market(BaseModel):
    id: str
    question: str
    yes_price: float = Field(ge=0, le=1)
    volume: float = 0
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
