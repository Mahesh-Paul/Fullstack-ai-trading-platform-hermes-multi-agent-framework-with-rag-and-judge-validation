# 🏛️ Hermes — Full-Stack AI Trading & Signal Validation Platform

Hermes is a full-stack web application built with **TypeScript + React**, **FastAPI**, **Docker**, and **LangGraph**. It combines specialized AI agents, quantitative backtesting, and an automated **Judge Agent** to analyze stocks and validate trading decisions against real market data.

---

## ✨ What Makes Hermes Stand Out

- **Full-Stack TypeScript + FastAPI Architecture:** Strongly typed React dashboard (`App.tsx`, `types.ts`) connected to an async FastAPI REST backend with clean error handling and fallback protection.
- **Two-Stage Decision Governance:**
  1. **Pre-Trade Risk Gating:** Every signal is checked against historical `VectorBT` backtests (Sharpe ratio and `-30%` max drawdown limit) before approval.
  2. **Post-Decision Judge Agent:** An independent AI Judge audits agent outputs against real market data (`yfinance`) and scores them using a weighted formula:
     $$S_{\text{final}} = 0.40\,S_{\text{risk}} + 0.30\,S_{\text{accuracy}} + 0.15\,S_{\text{reasoning}} + 0.15\,S_{\text{overall}}$$
- **Dual Analysis Modes:**
  - **Investing Mode:** Evaluates company fundamentals (P/E, P/B, debt, ROE, cash flow) + news.
  - **Trading Mode:** Evaluates technical indicators (EMA, RSI, MACD, ATR, ADX, Bollinger Bands, Supertrend, Stochastic) + candlestick patterns.
- **RAG Financial Memory:** Uses **ChromaDB** to store and retrieve relevant past news context for sentiment analysis.
- **One-Command Docker Setup & CI:** Containerized with `Dockerfile` + `docker-compose.yml` and automated **GitHub Actions CI** for TypeScript builds and Python checks.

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
