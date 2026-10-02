import httpx
import pytest
from typer.testing import CliRunner
from types import SimpleNamespace
import anthropic

from edge import cli, news
from edge.estimator import build_estimator_prompt, estimate_probability
from edge.models import FairEstimate, Market


def test_news_keeps_source_urls_deduplicates_and_limits(monkeypatch):
    monkeypatch.setenv("BRAVE_SEARCH_API_KEY", "test-only")
    original_client = httpx.Client
    def handler(request):
        assert request.url.params["count"] == "2"
        assert request.headers["X-Subscription-Token"] == "test-only"
        return httpx.Response(200, json={"results": [
            {"title": "A", "description": "Context", "url": "https://example.org/a"},
            {"title": "Duplicate", "url": "https://example.org/a"},
            {"title": "Bad", "url": "javascript:alert(1)"},
            {"title": "B", "description": None, "url": "https://example.org/b"},
            {"title": "C", "url": "https://example.org/c"}]})
    monkeypatch.setattr(news.httpx, "Client",
                        lambda **kwargs: original_client(transport=httpx.MockTransport(handler), **kwargs))
    results = news.fetch_news("AI releases", max_results=2)
    assert [item["url"] for item in results] == ["https://example.org/a", "https://example.org/b"]
    assert results[1]["snippet"] == ""
    system, prompt = build_estimator_prompt("Q?", results)
    assert "https://example.org/a" in prompt and "untrusted" in system


def test_missing_news_and_llm_keys_fail_explicitly(monkeypatch):
    monkeypatch.delenv("BRAVE_SEARCH_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(ValueError, match="BRAVE_SEARCH_API_KEY"):
        news.fetch_news("Q?")
    with pytest.raises(ValueError, match="ANTHROPIC_API_KEY"):
        estimate_probability("Q?", [])


def test_llm_text_block_parsing_with_mocked_sdk(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-only")
    monkeypatch.delenv("ANTHROPIC_MODEL", raising=False)
    class FakeClient:
        def __init__(self, **kwargs):
            self.messages = self
        def __enter__(self):
            return self
        def __exit__(self, *args):
            return False
        def create(self, **kwargs):
            assert kwargs["model"] == "claude-sonnet-4-6"
            assert "https://example.org/a" in kwargs["messages"][0]["content"]
            return SimpleNamespace(content=[SimpleNamespace(type="text", text='```json\n{"probability": 0.7, "confidence": 0.5}\n```')])
    monkeypatch.setattr(anthropic, "Anthropic", FakeClient)
    estimate = estimate_probability("Q?", [{"title": "A", "url": "https://example.org/a"}])
    assert estimate.probability == 0.7 and estimate.confidence == 0.5


def test_news_http_error_propagates(monkeypatch):
    monkeypatch.setenv("BRAVE_SEARCH_API_KEY", "test-only")
    original_client = httpx.Client
    monkeypatch.setattr(news.httpx, "Client", lambda **kwargs: original_client(
        transport=httpx.MockTransport(lambda request: httpx.Response(429)), **kwargs))
    with pytest.raises(httpx.HTTPStatusError):
        news.fetch_news("Q?")


def test_documented_scan_command_and_mocked_live_pipeline(monkeypatch):
    runner = CliRunner()
    assert runner.invoke(cli.app, ["scan", "--dry-run"]).exit_code == 0
    assert runner.invoke(cli.app, ["scan", "--min-edge", "-0.1", "--dry-run"]).exit_code != 0
    monkeypatch.setattr(cli, "load_dotenv", lambda: None)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-only")
    monkeypatch.setenv("BRAVE_SEARCH_API_KEY", "test-only")
    async def fetch(**kwargs):
        return [Market(id="1", question="Will OpenAI launch a model?", yes_price=0.2)]
    async def unavailable(**kwargs):
        raise RuntimeError("fixture source offline")
    monkeypatch.setattr(cli.kalshi, "fetch_markets", fetch)
    monkeypatch.setattr(cli.polymarket, "fetch_markets", unavailable)
    monkeypatch.setattr(cli, "fetch_news", lambda question: [{"title": "News", "url": "https://example.org"}])
    monkeypatch.setattr(cli, "estimate_probability", lambda question, context: FairEstimate(probability=0.8, confidence=0.6))
    result = runner.invoke(cli.app, ["scan", "--limit", "2"])
    assert result.exit_code == 0, result.output
    assert "60.0%" in result.output and "fixture source offline" in result.output


def test_live_scan_failure_exits_nonzero(monkeypatch):
    monkeypatch.setattr(cli, "load_dotenv", lambda: None)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    result = CliRunner().invoke(cli.app, ["scan"])
    assert result.exit_code == 1 and "required" in result.output
