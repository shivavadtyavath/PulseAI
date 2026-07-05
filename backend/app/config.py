"""
PulseAI Configuration — 100% free/open-source stack.
All settings via Pydantic BaseSettings (reads from .env).
"""
from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "PulseAI"
    app_version: str = "1.0.0"
    debug: bool = True
    environment: str = "development"

    # Groq (free tier)
    groq_api_key: str = ""
    groq_analysis_model: str = "llama-3.3-70b-versatile"
    groq_vision_model: str = "meta-llama/llama-4-scout-17b-16e-instruct"
    groq_fast_model: str = "llama3-8b-8192"

    # Database
    database_url: str = "sqlite+aiosqlite:///./pulseai.db"

    # ChromaDB
    chroma_persist_dir: str = "./data/chroma"

    # Audio
    audio_output_dir: str = "./data/audio"

    # Charts
    charts_dir: str = "./data/charts"

    # Market Feed
    default_watchlist: List[str] = [
        "SPY", "AAPL", "MSFT", "GOOGL", "TSLA",
        "BTC-USD", "ETH-USD", "NVDA", "AMZN", "META",
    ]
    price_update_interval: int = 30  # seconds

    # CORS
    allowed_origins: List[str] = [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
    ]

    # RAG
    embedding_model: str = "all-MiniLM-L6-v2"
    chunk_size: int = 500
    chunk_overlap: int = 50
    rag_top_k: int = 5

    # Chart
    chart_period: str = "3mo"
    chart_interval: str = "1d"


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
