"""
PulseAI — FastAPI application entry point.
100% free/open-source stack: Groq + yfinance + ChromaDB + SQLite + edge-tts
"""
import os
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.routes.agents import router as agents_router
from app.api.routes.briefing import router as briefing_router
from app.api.routes.market import router as market_router
from app.api.routes.websocket import router as ws_router
from app.config import settings
from app.data.market_feed import market_feed
from app.models.database import create_tables
from app.utils.logger import configure_logging, get_logger

configure_logging(debug=settings.debug)
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    """Startup / shutdown lifecycle."""
    logger.info("pulseai.startup", version=settings.app_version)

    # Create required directories
    for d in [settings.audio_output_dir, settings.charts_dir, settings.chroma_persist_dir]:
        os.makedirs(d, exist_ok=True)

    # Init SQLite tables
    await create_tables()
    logger.info("pulseai.db_ready")

    # Pre-load sentence-transformers model (avoids first-request delay)
    try:
        from app.rag.embedder import get_model
        get_model()
    except Exception as e:
        logger.warning("pulseai.embedder_preload_failed", error=str(e))

    # Start market data feed
    await market_feed.start()
    logger.info("pulseai.market_feed_started")

    yield

    await market_feed.stop()
    logger.info("pulseai.shutdown")


app = FastAPI(
    title="PulseAI",
    description=(
        "Real-Time Multimodal Market Intelligence Agent — "
        "powered by Groq LLM, LangGraph, ChromaDB, yfinance, and edge-tts. "
        "100% free/open-source stack."
    ),
    version=settings.app_version,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ── Middleware ────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(GZipMiddleware, minimum_size=1000)

# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(market_router, prefix="/api/v1")
app.include_router(agents_router, prefix="/api/v1")
app.include_router(briefing_router, prefix="/api/v1")
app.include_router(ws_router)

# ── Static files (audio) ──────────────────────────────────────────────────────
if os.path.exists(settings.audio_output_dir):
    app.mount("/audio", StaticFiles(directory=settings.audio_output_dir), name="audio")


# ── Health ────────────────────────────────────────────────────────────────────
@app.get("/", include_in_schema=False)
async def root():
    return {"service": "PulseAI", "version": settings.app_version, "status": "running"}


@app.get("/health", tags=["health"])
async def health():
    from app.rag.vector_store import vector_store
    return {
        "status": "healthy",
        "version": settings.app_version,
        "market_feed_running": market_feed._running,
        "watchlist_size": len(market_feed.watchlist),
        "rag_vectors": vector_store.total_vectors,
        "stack": "100% free — Groq + yfinance + ChromaDB + SQLite + edge-tts",
    }
