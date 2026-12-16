# 🏛️ Hermes — Full-Stack AI Trading & Signal Validation Platform

Hermes is a full-stack web application built with **TypeScript + React**, **FastAPI**, **Docker**, and **LangGraph**. It combines specialized AI agents, quantitative backtesting, and an automated **Judge Agent** to analyze stocks and validate trading decisions against real market data.

---

## ✨ What Makes Hermes Stand Out

- **Full-Stack TypeScript + FastAPI Architecture:** Strongly typed React dashboard ([App.tsx](frontend/src/App.tsx), [types.ts](frontend/src/types.ts)) connected to an async FastAPI REST backend with clean error handling and fallback protection.
- **LangGraph Agentic Orchestration:** Coordinates specialized AI agents (`News → SimTrading → Risk → Manager → Judge`) through a shared typed state (`HermesPipelineState`), separating domain reasoning instead of overloading one prompt.
- **Two-Stage Decision Governance:**
  1. **Pre-Trade Risk Gating:** Every signal is checked against historical `VectorBT` backtests (Sharpe ratio and `-30%` max drawdown limit) before approval.
  2. **Post-Decision Judge Agent:** An independent AI Judge audits agent outputs against real market data (`yfinance`) and scores them using a weighted formula:
     $$S_{\text{final}} = 0.40\,S_{\text{risk}} + 0.30\,S_{\text{accuracy}} + 0.15\,S_{\text{reasoning}} + 0.15\,S_{\text{overall}}$$
- **Ground-Truth Fact-Checking (Anti-Hallucination):** The Judge Agent independently fetches live `yfinance` metrics (7-day movement, 30-day volatility, 6-month max drawdown, RSI-14, 50/200 EMA) to catch inaccurate pricing or contradictory reasoning.
- **Deterministic Guardrails & API Fallbacks:** Combines `Gemini 2.5 Flash` reasoning with exact Python math (`calculate_novelty_score`), a hard risk floor (`S_risk >= 5.0` for `APPROVED`), and rule-based fallbacks when external APIs fail.
- **Dual Analysis Modes:**
  - **Investing Mode:** Evaluates company fundamentals (P/E, P/B, debt, ROE, cash flow) + news (`STRONG BUY / BUY / HOLD / AVOID`).
  - **Trading Mode:** Evaluates technical indicators (EMA, RSI, MACD, ATR, ADX, Bollinger Bands, Supertrend, Stochastic) + candlestick patterns (`BUY / SELL / HOLD` with Entry, Stop-Loss, Target).
- **RAG Financial Memory:** Uses **ChromaDB** (`market_memory`) to store and retrieve top-10 relevant past news contexts for sentiment analysis.
- **One-Command Docker Setup & CI:** Containerized with `Dockerfile` + `docker-compose.yml` and automated **GitHub Actions CI** for TypeScript builds and Python checks.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    UI["TypeScript + React Dashboard"] --> API["FastAPI REST Backend"]
    API --> LG["LangGraph Multi-Agent Pipeline"]
    LG --> NA["News Sentiment Agent"]
    LG --> TA["Technical / Trading Agent"]
    LG --> FA["Fundamental Agent"]
    LG --> RA["Risk Analyst Agent"]
    NA & TA & FA & RA --> MA["Portfolio Manager Agent"]
    MA --> JA["Judge Agent (Ground-Truth Audit)"]
    DB[("ChromaDB RAG Memory + CSVs")] <--> LG
    VBT["VectorBT Backtesting (10/50 MA)"] --> RA
    JA --> UI
```

---

## 🤖 Multi-Agent Pipeline

| Agent | File | Role |
|---|---|---|
| **News Analyst** | `hermes/agents/news_analysis.py` | Queries ChromaDB (`market_memory`, top-10) to classify sentiment (`BULLISH / BEARISH / NEUTRAL`) |
| **Fundamental Analyst** | `hermes/agents/fundamental_analyst.py` | Analyzes P/E, P/B, debt, ROE, and cash flow via `yfinance` for Investing Mode |
| **Technical Analyst** | `hermes/agents/technical_analyst.py` | Computes EMA, RSI, MACD, ATR, ADX, Bollinger Bands, Supertrend & patterns for Trading Mode |
| **Simulated Trading Agent** | `hermes/agents/sim_trading_analyst.py` | Combines news sentiment + `VectorBT` backtest metrics into `BUY / SELL / HOLD` signals |
| **Risk Analyst** | `hermes/agents/risk_analyst.py` | Enforces risk rules (rejects `< -30%` max drawdown, reduces size when Sharpe `< 1.0`) |
| **Portfolio Manager** | `hermes/agents/manager.py` | Synthesizes all analyst & risk reports into final action and position size |
| **Judge Agent** | `hermes/agents/judge_agent.py` | Audits decisions against live `yfinance` ground-truth data and computes weighted `S_final` |

---

## 📊 Sample Backtest & Judge Results (2-Year History)

| Ticker | 10/50 MA Return | Sharpe Ratio | Max Drawdown | Manager Action (Size) | Judge `S_final` (Verdict) |
|---|---:|---:|---:|---|---|
| **GOOGL** | `+105.05%` | `2.33` | `-12.29%` | `BUY (15%)` | `9.28 / 10` (`APPROVED`) |
| **AAPL** | `+20.27%` | `0.75` | `-23.75%` | `BUY (10%)` | `9.06 / 10` (`APPROVED`) |
| **NVDA** | `+23.41%` | `0.66` | `-19.44%` | `BUY (10%)` | `8.34 / 10` (`APPROVED`) |
| **MSFT** | `+1.03%` | `0.13` | `-15.24%` | `HOLD (5%)` | `6.62 / 10` (`REDUCED`) |
| **META** | `-21.40%` | `-0.60` | `-42.26%` | `HOLD (0%)` | `4.78 / 10` (`REJECTED`) |

---

## 📁 Project Structure

```text
├── frontend/                   # TypeScript + React Dashboard
│   ├── src/
│   │   ├── App.tsx             # Main dashboard UI & charts
│   │   ├── types.ts            # TypeScript interfaces for API & Judge responses
│   │   └── index.tsx           # React entry point
│   ├── tsconfig.json
│   └── Dockerfile
├── hermes/                     # FastAPI Backend & Multi-Agent Engine
│   ├── agents/                 # News, Fundamental, Technical, Risk, Manager, Judge, LangGraph
│   ├── api/main.py             # FastAPI REST endpoints
│   ├── data/                   # Ingestion scripts & CSV storage
│   ├── evaluation/             # Forward testing & evaluation scripts
│   ├── memory/                 # ChromaDB persistent vector store
│   ├── simulation/backtest.py  # VectorBT 10/50 MA crossover backtester
│   └── Dockerfile
├── .github/workflows/ci.yml    # GitHub Actions CI (TS build + Python check)
└── docker-compose.yml          # One-command full-stack container setup
```

---

## 🧰 Tech Stack

- **Frontend:** TypeScript, React, Axios, Recharts
- **Backend:** Python, FastAPI, Uvicorn, Pandas, NumPy
- **AI & Orchestration:** LangChain, LangGraph, Gemini 2.5 Flash, ChromaDB (RAG)
- **Quantitative & Data:** VectorBT, yfinance, Finnhub, NewsAPI
- **DevOps:** Docker, Docker Compose, GitHub Actions CI

---

## 🚀 Quick Start

### Option 1: Run with Docker (Recommended)
1. Copy `.env.example` to `hermes/.env` and add your API keys (`GEMINI_API_KEY`, `FINNHUB_API_KEY`, `NEWS_API_KEY`).
2. Start the full stack in one command:
   ```bash
   docker compose up --build
   ```
3. Open **Frontend:** `http://localhost:3000` | **Backend API Docs:** `http://localhost:8000/docs`

### Option 2: Run Locally (Without Docker)
1. **Backend:**
   ```bash
   cd hermes
   pip install -r requirements.txt
   uvicorn api.main:app --reload --port 8000
   ```
2. **Frontend:**
   ```bash
   cd frontend
   npm install --legacy-peer-deps
   npm start
   ```

---

## 📡 Key API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/analyze/investing/{ticker}` | Live fundamental analysis + Judge score |
| `GET` | `/analyze/trading/{ticker}` | Live technical analysis + Judge score |
| `GET` | `/signals` | Manager Agent final portfolio decisions |
| `GET` | `/backtest` | VectorBT 2-year backtest metrics |
| `GET` | `/risk` | Risk Analyst assessments & position sizes |
| `GET` | `/judge/evaluations` | Judge Agent weighted scores & verdicts |
| `GET` | `/judge/evaluate/{ticker}` | Trigger live Judge evaluation for a ticker |

> **Disclaimer:** Hermes is an academic/research decision-support prototype and not financial advice.
