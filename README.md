# AI News-to-Edge Scanner

Pulls live prediction markets (Kalshi, Polymarket) + recent news, uses LLM to estimate fair probability, flags price divergences as potential edge opportunities.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/downloads/)

> ⚠️ **Research tool only — not financial/trading advice.** LLM estimates can be wrong; markets are often efficient. Always do your own analysis.

![Edge Scan](assets/edge-scan.svg)

## Features

- **Multi-source markets** — Kalshi REST + Polymarket CLOB clients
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
KALSHI_API_KEY=...                   # Optional — live Kalshi markets
POLYMARKET_API_KEY=...               # Optional — live Polymarket markets
```

Without market API keys, use `--dry-run` to demo with sample data.

### 2. Scan for edges

```bash
# Scan AI-related markets, show edges > 5%
python -m edge.cli scan --category ai --min-edge 0.05

# Demo with sample data (no API keys needed)
python -m edge.cli scan --dry-run

# All categories
python -m edge.cli scan --min-edge 0.03
```

### Example Output

```
Edge Scanner — AI Category

  #  Market                           Source    Mkt    Fair   Edge   Dir.  Kelly
  1  GPT-5 released before Oct 2025   Kalshi   0.32   0.55  +0.23   BUY  14.2%
  2  EU AI Act enforced by 2026       Poly     0.78   0.62  −0.16  SELL   8.1%
  3  Claude passes bar exam 90%+      Kalshi   0.45   0.58  +0.13   BUY   6.9%

5 markets | min edge: 0.05 | Kelly fractions assume $10K bankroll
```

## How It Works

1. **Fetch markets** — pulls active markets from Kalshi and/or Polymarket APIs
2. **Gather context** — retrieves recent news related to each market question
3. **LLM estimation** — sends market question + news context to Claude, requesting a structured response: estimated probability, confidence level, key evidence, reasoning
4. **Edge calculation** — `edge = fair_estimate − market_price`, direction (BUY if underpriced, SELL if overpriced), Kelly criterion for position sizing
5. **Rank & display** — results sorted by absolute edge, displayed in a color-coded terminal table

### Kelly Criterion

Kelly fraction = `edge / odds` — the theoretically optimal bet size. Displayed as a guide; real position sizing should use fractional Kelly (¼ or ½) to account for estimation error.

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
    └── polymarket.py    # Polymarket CLOB client
```

## Roadmap

- [ ] Historical edge tracking (did the model's estimates converge?)
- [ ] Metaculus + Manifold market sources
- [ ] Confidence-weighted Kelly sizing
- [ ] Slack/Telegram alerts for large edges

## License

MIT
