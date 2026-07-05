"""Pydantic schemas for PulseAI API."""
from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


# ── Market ────────────────────────────────────────────────────────────────────

class MarketSnapshotSchema(BaseModel):
    symbol: str
    price: float
    open_price: Optional[float] = None
    high: Optional[float] = None
    low: Optional[float] = None
    volume: Optional[float] = None
    change_pct: Optional[float] = None
    market_cap: Optional[float] = None
    timestamp: Optional[datetime] = None

    model_config = {"from_attributes": True}


class HistoryPoint(BaseModel):
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: float


class ChartResponse(BaseModel):
    symbol: str
    period: str
    interval: str
    chart_base64: str  # base64 PNG
    indicators: Dict[str, Any] = {}


# ── News ─────────────────────────────────────────────────────────────────────

class NewsItemSchema(BaseModel):
    id: Optional[int] = None
    title: str
    url: str
    source: Optional[str] = None
    summary: Optional[str] = None
    symbols: Optional[str] = None
    sentiment: Optional[str] = None
    published_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


# ── Analysis ──────────────────────────────────────────────────────────────────

class VisionAnalysis(BaseModel):
    symbol: str
    trend: str = "neutral"  # bullish | bearish | neutral
    pattern: Optional[str] = None
    support_level: Optional[float] = None
    resistance_level: Optional[float] = None
    signal: str = "hold"  # buy | sell | hold
    confidence: float = 0.5
    reasoning: str = ""


class TextAnalysis(BaseModel):
    symbol: str
    overall_sentiment: str = "neutral"
    key_risks: List[str] = []
    opportunities: List[str] = []
    price_outlook: str = ""
    confidence: float = 0.5
    news_summary: str = ""


class CombinedAnalysis(BaseModel):
    symbol: str
    vision: Optional[VisionAnalysis] = None
    text: Optional[TextAnalysis] = None
    final_signal: str = "hold"
    final_confidence: float = 0.5
    summary: str = ""
    created_at: Optional[datetime] = None


class AnalyzeRequest(BaseModel):
    symbols: List[str] = Field(default_factory=list)


class AnalyzeResponse(BaseModel):
    status: str
    analyses: List[CombinedAnalysis] = []
    pipeline_duration_ms: Optional[int] = None


# ── Briefing ──────────────────────────────────────────────────────────────────

class BriefingResponse(BaseModel):
    id: Optional[int] = None
    title: str
    symbols: str
    script: str
    audio_available: bool = False
    audio_url: Optional[str] = None
    duration_seconds: Optional[int] = None
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class GenerateBriefingRequest(BaseModel):
    symbols: Optional[List[str]] = None  # defaults to watchlist


# ── RAG ───────────────────────────────────────────────────────────────────────

class IngestRequest(BaseModel):
    source: str
    source_type: str = "text"  # text | url
    metadata: Dict[str, Any] = {}


class IngestResponse(BaseModel):
    success: bool
    chunks_indexed: int
    source: str
    message: str


# ── WebSocket Messages ────────────────────────────────────────────────────────

class WSMessage(BaseModel):
    type: str  # price_update | analysis_complete | briefing_ready | error
    data: Dict[str, Any] = {}
    timestamp: Optional[datetime] = None
