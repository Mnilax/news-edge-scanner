"""LLM fair probability estimator."""
from __future__ import annotations
import os, json
from edge.models import FairEstimate

def build_estimator_prompt(question: str, news: list[dict]) -> tuple[str, str]:
    news_text = "\n".join(f"- {n.get('title', '')}: {n.get('snippet', '')}" for n in news) or "No relevant news found."
    system = """You are an expert prediction market analyst. Estimate the fair probability of YES for the given market question.
Respond with ONLY valid JSON: {"probability": 0.0-1.0, "confidence": 0.0-1.0, "reasoning": "...", "key_evidence": ["..."]}
If insufficient evidence, set confidence < 0.3. Never invent data."""
    user = f"""Market question: {question}\n\nRecent relevant news:\n{news_text}\n\nEstimate P(YES):"""
    return system, user

def estimate_probability(question: str, news: list[dict]) -> FairEstimate:
    """Call LLM to estimate fair probability. Requires ANTHROPIC_API_KEY."""
    import anthropic
    key = os.getenv("ANTHROPIC_API_KEY", "")
    if not key or key.startswith("sk-ant-your"):
        return FairEstimate(probability=0.5, confidence=0.1, reasoning="API key not set", key_evidence=[])
    client = anthropic.Anthropic(api_key=key)
    system, user = build_estimator_prompt(question, news)
    resp = client.messages.create(model=os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-20250514"),
        max_tokens=1024, temperature=0.0, system=system, messages=[{"role": "user", "content": user}])
    text = resp.content[0].text.strip()
    if text.startswith("```"): text = text.split("```")[1].removeprefix("json")
    data = json.loads(text)
    return FairEstimate(**data)
