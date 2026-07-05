"""MCP Tool: Financial news via free RSS feeds."""
from typing import Any, Dict, List

from app.data.news_fetcher import news_fetcher
from app.utils.logger import get_logger

logger = get_logger(__name__)


async def get_financial_news(symbols: List[str], limit: int = 10) -> Dict[str, Any]:
    """Fetch recent financial news for given symbols using free RSS feeds."""
    limit = max(1, min(50, limit))
    try:
        items = await news_fetcher.fetch_for_symbols(symbols)
        articles = [
            {
                "title": item.get("title", ""),
                "source": item.get("source", ""),
                "url": item.get("url", ""),
                "published_at": str(item.get("published_at", "")),
                "summary": item.get("summary", ""),
            }
            for item in items[:limit]
        ]
        return {"symbols": symbols, "count": len(articles), "articles": articles, "success": True}
    except Exception as exc:
        return {"symbols": symbols, "error": str(exc), "articles": [], "success": False}
