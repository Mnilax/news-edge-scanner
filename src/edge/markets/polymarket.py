"""Polymarket CLOB client."""
from __future__ import annotations
import httpx
from edge.models import Market

BASE_URL = "https://clob.polymarket.com"

async def fetch_markets(category: str = "ai", limit: int = 50) -> list[Market]:
    """Fetch open markets from Polymarket."""
    async with httpx.AsyncClient() as client:
        resp = await client.get(f"{BASE_URL}/markets", params={"limit": limit, "active": True})
        resp.raise_for_status()
        data = resp.json()
    markets = []
    for m in data if isinstance(data, list) else data.get("data", []):
        tokens = m.get("tokens", [{}])
        yes_price = tokens[0].get("price", 0.5) if tokens else 0.5
        markets.append(Market(
            id=m.get("condition_id", ""),
            question=m.get("question", ""),
            yes_price=float(yes_price),
            volume=float(m.get("volume", 0)),
            close_date=m.get("end_date_iso", ""),
            url=f"https://polymarket.com/event/{m.get('condition_id', '')}",
            source="polymarket",
            category=category,
        ))
    return markets
