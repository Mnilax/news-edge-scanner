"""Kalshi API client."""
from __future__ import annotations
import os, httpx
from edge.models import Market

BASE_URL = os.getenv("KALSHI_API_URL", "https://trading-api.kalshi.com/trade-api/v2")

async def fetch_markets(category: str = "ai", limit: int = 50) -> list[Market]:
    """Fetch open markets from Kalshi."""
    async with httpx.AsyncClient() as client:
        resp = await client.get(f"{BASE_URL}/markets", params={"status": "open", "limit": limit})
        resp.raise_for_status()
        data = resp.json()
    markets = []
    for m in data.get("markets", []):
        markets.append(Market(
            id=m.get("ticker", ""),
            question=m.get("title", ""),
            yes_price=m.get("yes_ask", 0) / 100 if m.get("yes_ask") else 0.5,
            volume=m.get("volume", 0),
            close_date=m.get("close_time", ""),
            url=f"https://kalshi.com/markets/{m.get('ticker', '')}",
            source="kalshi",
            category=category,
        ))
    return markets
