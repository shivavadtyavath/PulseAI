"""MCP Tool: Real-time price data using yfinance (free)."""
import asyncio
from typing import Any, Dict

import yfinance as yf

from app.data.market_feed import market_feed
from app.utils.logger import get_logger

logger = get_logger(__name__)


async def get_real_time_price(symbol: str) -> Dict[str, Any]:
    snap = market_feed.get_snapshot(symbol.upper())
    if snap:
        return {**snap, "success": True}

    # Fallback: direct yfinance query
    loop = asyncio.get_event_loop()
    try:
        def _fetch():
            ticker = yf.Ticker(symbol)
            info = ticker.fast_info
            price = float(getattr(info, "last_price", None) or 0)
            prev = float(getattr(info, "previous_close", price) or price)
            chg_pct = round(((price - prev) / prev) * 100, 2) if prev else 0.0
            return {"symbol": symbol, "price": price, "change_pct": chg_pct, "success": True}
        return await loop.run_in_executor(None, _fetch)
    except Exception as exc:
        return {"symbol": symbol, "error": str(exc), "success": False}


async def get_market_summary() -> Dict[str, Any]:
    snapshots = market_feed.get_all_snapshots()
    return {
        "symbols": snapshots,
        "total_symbols": len(snapshots),
        "watchlist": market_feed.watchlist,
        "success": True,
    }
