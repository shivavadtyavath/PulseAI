# 🧠 PulseAI — Real-Time Multimodal Market Intelligence Agent

> **The only open-source AI agent that reads stock charts visually, fetches news via RAG, and delivers voice market briefings — all in real-time. 100% free stack.**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.11](https://img.shields.io/badge/Python-3.11-green.svg)](https://python.org)
[![Next.js 15](https://img.shields.io/badge/Next.js-15-black.svg)](https://nextjs.org)
[![Groq](https://img.shields.io/badge/LLM-Groq%20Free%20Tier-orange.svg)](https://console.groq.com)

---

## 🎯 What Makes This Unique

Most financial AI tools are either:
- Simple chatbots that can't see charts
- Paid tools ($200+/month) with vendor lock-in
- Demo projects with no real architecture

**PulseAI is different:**
1. **Vision AI reads candlestick charts** — sends real chart images to Groq Vision LLM, extracts support/resistance levels, detects patterns
2. **LangGraph multi-agent pipeline** — 4 specialized agents working in sequence: Research → Vision → Analysis → Briefing
3. **Spoken voice briefings** — converts AI analysis to professional speech via edge-tts (free, offline-capable)
4. **RAG over live news** — ChromaDB + sentence-transformers embeds and retrieves relevant news per symbol
5. **WebSocket streaming** — live price updates pushed to dashboard every 30 seconds
6. **MCP server** — exposes market tools via Model Context Protocol for AI assistant integration

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        PulseAI System                           │
│                                                                 │
│  ┌──────────────┐    ┌──────────────────────────────────────┐  │
│  │   Frontend   │    │            FastAPI Backend            │  │
│  │  (Next.js)   │◄──►│                                      │  │
│  │              │    │  ┌────────────────────────────────┐  │  │
│  │ • WatchList  │    │  │     LangGraph Pipeline         │  │  │
│  │ • CandleChart│    │  │                                │  │  │
│  │ • AI Analysis│    │  │  Research → Vision → Analysis  │  │  │
│  │ • Voice Brief│    │  │            → Briefing          │  │  │
│  │ • Agent Flow │    │  └────────────────────────────────┘  │  │
│  └──────────────┘    │                                      │  │
│        ▲ WS          │  ┌──────────┐  ┌────────────────┐   │  │
│        │             │  │ ChromaDB │  │   SQLite DB    │   │  │
│        │             │  │(RAG/News)│  │ (History/Cache)│   │  │
│        │             │  └──────────┘  └────────────────┘   │  │
│        │             │                                      │  │
│        │             │  ┌──────────┐  ┌────────────────┐   │  │
│        │             │  │ yfinance │  │  edge-tts      │   │  │
│        │             │  │(FREE mkt)│  │ (FREE voice)   │   │  │
│        │             │  └──────────┘  └────────────────┘   │  │
│        │             └──────────────────────────────────────┘  │
│        │                          │                            │
│        └──────── WebSocket ───────┘                            │
└─────────────────────────────────────────────────────────────────┘

External APIs: Groq (FREE tier) — LLM + Vision
Data: yfinance (FREE) + RSS feeds (FREE)
Voice: edge-tts (FREE, uses MS Edge TTS)
Vector DB: ChromaDB (LOCAL, FREE)
Embeddings: sentence-transformers all-MiniLM-L6-v2 (LOCAL, FREE)
```

---

## 💰 Cost: $0

| Component | Tool | Cost |
|-----------|------|------|
| LLM (text + vision) | Groq API free tier | **$0** |
| Market data | yfinance | **$0** |
| News | RSS feeds (Reuters, BBC, Yahoo) | **$0** |
| Voice/TTS | edge-tts (Microsoft Edge TTS) | **$0** |
| Vector DB | ChromaDB (local) | **$0** |
| Embeddings | sentence-transformers (local CPU) | **$0** |
| Database | SQLite | **$0** |
| **Total** | | **$0/month** |

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 20+
- Free Groq API key → [console.groq.com](https://console.groq.com) (no credit card)

### 1. Clone & setup backend
```bash
git clone https://github.com/YOUR_USERNAME/PulseAI
cd PulseAI/backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac

pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env → add your free GROQ_API_KEY
```

### 2. Run backend
```bash
uvicorn app.main:app --reload --port 8000
```
Open → http://localhost:8000/docs

### 3. Setup & run frontend
```bash
cd ../frontend
npm install
npm run dev
```
Open → http://localhost:3000

### 4. Use PulseAI
1. **Dashboard loads** with live prices (via yfinance)
2. **Click a symbol** to see candlestick chart with RSI, MACD, Bollinger Bands
3. **Click "Run Analysis"** → LangGraph pipeline runs 4 agents:
   - Research Agent fetches news + runs RAG
   - Vision Agent sends chart image to Groq Vision for analysis
   - Analysis Agent synthesizes a final BUY/SELL/HOLD signal
   - Briefing Agent writes a 60-second script + converts to MP3
4. **Click "Generate"** in the Briefing panel to hear the market briefing

---

## 📁 Project Structure

```
PulseAI/
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   │   ├── research_agent.py     # News fetch + RAG analysis
│   │   │   ├── vision_agent.py       # Chart → Groq Vision → analysis
│   │   │   ├── analysis_agent.py     # Synthesis + signal generation
│   │   │   ├── briefing_agent.py     # Script + edge-tts voice
│   │   │   └── orchestrator.py       # LangGraph StateGraph pipeline
│   │   ├── data/
│   │   │   ├── market_feed.py        # yfinance real-time feed + WebSocket
│   │   │   ├── chart_generator.py    # mplfinance dark charts + indicators
│   │   │   └── news_fetcher.py       # RSS feed aggregator (free)
│   │   ├── rag/
│   │   │   ├── embedder.py           # sentence-transformers (local)
│   │   │   ├── vector_store.py       # ChromaDB (local persistent)
│   │   │   └── pipeline.py           # Ingest + retrieve context
│   │   ├── api/routes/               # FastAPI routers
│   │   ├── models/                   # SQLAlchemy + Pydantic schemas
│   │   ├── mcp/server.py             # MCP server (Model Context Protocol)
│   │   └── main.py                   # FastAPI app + lifespan
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── app/                      # Next.js App Router
│       ├── components/               # WatchList, Chart, Analysis, Briefing, Pipeline
│       ├── hooks/useWebSocket.ts     # Auto-reconnect WebSocket
│       ├── store/marketStore.ts      # Zustand global state
│       └── lib/                      # API client + TypeScript types
├── docker-compose.yml
└── README.md
```

---

## 🔌 API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | System health + RAG vector count |
| GET | `/api/v1/market/snapshot` | All live prices |
| GET | `/api/v1/market/chart/{symbol}` | Base64 candlestick chart |
| POST | `/api/v1/agents/analyze` | Run full LangGraph pipeline |
| GET | `/api/v1/agents/status` | Pipeline status |
| POST | `/api/v1/briefing/generate` | Generate voice briefing |
| GET | `/api/v1/briefing/audio/{id}` | Stream MP3 briefing |
| WS | `/ws` | Live price streaming |

---

## 🧩 MCP Integration

PulseAI exposes a Model Context Protocol server, allowing Claude Desktop or other MCP-compatible AI assistants to query live market data:

```json
{
  "mcpServers": {
    "pulseai": {
      "command": "python",
      "args": ["-m", "app.mcp.server"],
      "cwd": "./backend"
    }
  }
}
```

Available tools: `get_market_data`, `get_watchlist`, `get_market_summary`

---

## 🧰 Tech Stack

| Layer | Technology |
|-------|------------|
| LLM | Groq API (`llama-3.3-70b`, `llama-4-scout` vision) — free |
| Agent Orchestration | LangGraph (StateGraph) |
| Embeddings | sentence-transformers `all-MiniLM-L6-v2` (local CPU) |
| Vector DB | ChromaDB (local persistent) |
| Market Data | yfinance |
| News | feedparser + RSS (Reuters, BBC, Yahoo Finance) |
| Charts | mplfinance + matplotlib + pandas-ta |
| TTS Voice | edge-tts (Microsoft Edge TTS, free) |
| Backend | FastAPI + uvicorn + SQLAlchemy + aiosqlite |
| Frontend | Next.js 15 + Tailwind CSS + Recharts + Zustand |
| Real-time | WebSocket (FastAPI native) |
| MCP | mcp Python SDK |
| CI/CD | GitHub Actions |
| Container | Docker + Docker Compose |

---

## 📊 Resume Bullets (copy-paste ready)

- Architected a **multimodal AI market intelligence platform** integrating Groq Vision LLM for visual candlestick chart analysis, LangGraph multi-agent orchestration (Research → Vision → Analysis → Briefing agents), and ChromaDB RAG over live financial news, delivering real-time BUY/SELL/HOLD signals across 10+ symbols
- Engineered a **zero-cost AI pipeline** using sentence-transformers (local embeddings), edge-tts (free TTS), yfinance (free market data), and RSS news aggregation — achieving production-grade capabilities at $0/month infrastructure cost
- Built a **real-time WebSocket streaming dashboard** in Next.js with live price feeds, AI-generated candlestick chart analysis, voice briefing audio player, and LangGraph agent execution visualization

---

## 📄 License

MIT — free to use, modify, and deploy.
