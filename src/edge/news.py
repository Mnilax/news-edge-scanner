"""News collection for market context."""
from __future__ import annotations

import os
from urllib.parse import urlparse

import httpx

NEWS_URL = "https://api.search.brave.com/res/v1/news/search"

def fetch_news(query: str, max_results: int = 5) -> list[dict]:
    """Fetch recent news with Brave Search; never substitute invented context."""
    if not query.strip() or len(query) > 400 or len(query.split()) > 50:
        raise ValueError("news query must contain 1-400 characters and at most 50 words")
    if not 1 <= max_results <= 50:
        raise ValueError("max_results must be between 1 and 50")
    key = os.getenv("BRAVE_SEARCH_API_KEY", "").strip()
    if not key:
        raise ValueError("BRAVE_SEARCH_API_KEY is required for live news")
    with httpx.Client(timeout=20.0) as client:
        response = client.get(NEWS_URL, params={"q": query, "count": max_results, "freshness": "pw"},
                              headers={"Accept": "application/json", "X-Subscription-Token": key})
        response.raise_for_status()
        data = response.json()
    if not isinstance(data, dict) or not isinstance(data.get("results"), list):
        raise TypeError("Invalid news search response")
    news = []
    seen_urls = set()
    for item in data["results"]:
        if not isinstance(item, dict):
            continue
        title, url = item.get("title"), item.get("url")
        if not isinstance(title, str) or not isinstance(url, str):
            continue
        parsed = urlparse(url)
        if not title.strip() or parsed.scheme not in ("http", "https") or not parsed.netloc or url in seen_urls:
            continue
        snippet = item.get("description")
        news.append({"title": title, "snippet": snippet if isinstance(snippet, str) else "", "url": url})
        seen_urls.add(url)
        if len(news) == max_results:
            break
    return news
