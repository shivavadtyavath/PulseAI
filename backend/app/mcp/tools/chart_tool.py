"""MCP Tool: Chart generation using mplfinance (free)."""
from typing import Any, Dict

from app.data.chart_generator import chart_generator
from app.data.market_feed import market_feed
from app.utils.logger import get_logger

logger = get_logger(__name__)


async def generate_candlestick_chart(symbol: str, period: str = "3mo") -> Dict[str, Any]:
    try:
        df = market_feed.get_history(symbol.upper(), period=period)
        if df is None or df.empty:
            return {"symbol": symbol, "error": "No data", "success": False}
        b64, path = await chart_generator.generate(symbol.upper(), df, period)
        return {
            "symbol": symbol,
            "period": period,
            "image_base64": b64,
            "file_path": path,
            "success": True,
        }
    except Exception as exc:
        return {"symbol": symbol, "error": str(exc), "success": False}
