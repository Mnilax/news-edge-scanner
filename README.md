# AI News-to-Edge Scanner

Pulls live prediction markets (Kalshi, Polymarket) + recent news, uses LLM to estimate fair probability, flags price divergences as potential edge opportunities.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/downloads/)

> ⚠️ **Research tool only — not financial/trading advice.** LLM estimates can be wrong; markets are often efficient. Always do your own analysis.

![Edge Scan](assets/edge-scan.svg)

## Features

- **Multi-source markets** — public Kalshi REST + Polymarket Gamma clients
- **LLM estimation** — structured JSON output (probability, confidence, reasoning, evidence)
- **Edge calculation** — pure functions: |fair − market|, direction, Kelly sizing
- **Rich terminal UI** — ranked table with color-coded edge direction

## Install

```bash
pip install -e .
```

## Quickstart

### 1. Configure API keys

```bash
cp .env.example .env
```

Add to `.env`:
```
ANTHROPIC_API_KEY=sk-ant-...        # Required — LLM fair-value estimation
BRAVE_SEARCH_API_KEY=...            # Required — recent news context
```

Public market data requires no keys. Live scans use the configured Anthropic and Brave accounts; their normal API charges and quotas apply. `--dry-run` uses bundled examples without network requests. The default model is `claude-sonnet-4-6`, the [documented replacement](https://platform.claude.com/docs/en/about-claude/model-deprecations) for retired Sonnet 4. `ANTHROPIC_MODEL` overrides it; availability depends on the account.

### 2. Scan for edges

```bash
# Scan AI-related markets, show edges > 5%
python -m edge.cli scan --category ai --min-edge 0.05

# Demo with sample data (no API keys needed)
python -m edge.cli scan --dry-run

# All categories
python -m edge.cli scan --category all --min-edge 0.03 --limit 10
```

### Example Output

```
Scanning ai markets (min edge: 0.05)
Dry run — using sample data

Market                                   Price  Fair P  Edge   Dir         Conf
Will GPT-5 be released by Dec 2026?         72%     85%   13.0%  underpriced 70%
```

## How It Works

1. **Fetch markets** — pulls active markets from Kalshi and/or Polymarket APIs
2. **Gather context** — retrieves up to five news articles from the past week through [Brave News Search](https://api-dashboard.search.brave.com/app/documentation/news-search/get-started), retaining title, excerpt, and source URL
3. **LLM estimation** — sends market question + news context to Claude, requesting a structured response: estimated probability, confidence level, key evidence, reasoning
4. **Edge calculation** — display `abs(fair_estimate − market_price)` with underpriced, overpriced, or fair direction
5. **Rank & display** — results sorted by absolute edge, displayed in a color-coded terminal table

Each source fetches one bounded market page. `--category ai` filters question keywords; `--category all` disables this filter, and other values match question text. `--limit` bounds each source page and the number of LLM estimates (default 10, maximum 100); this is not a complete market inventory. A failed market source is reported and the other can continue. News or estimation failures exit nonzero without substituting fabricated evidence or a default fair probability. Empty news results are passed explicitly as missing evidence.

### Experimental Kelly Helper

The library's `kelly_fraction` helper computes `(edge × confidence / odds) × bankroll_fraction`, clamped to 0–0.1. This is a simplified heuristic, is not displayed by the CLI, and does not establish an optimal or suitable position size.

## Architecture

```
src/edge/
├── cli.py              # Typer CLI: scan command
├── edge.py             # Edge calculation: pure functions
├── estimator.py        # LLM fair-probability estimator
├── models.py           # Pydantic models: Market, Edge, Estimate
├── news.py             # News context fetcher
└── markets/
    ├── kalshi.py        # Kalshi REST API client
    └── polymarket.py    # Polymarket Gamma client
```

## Roadmap

- [ ] Historical edge tracking (did the model's estimates converge?)
- [ ] Metaculus + Manifold market sources
- [ ] Confidence-weighted Kelly sizing
- [ ] Slack/Telegram alerts for large edges

## License

MIT
