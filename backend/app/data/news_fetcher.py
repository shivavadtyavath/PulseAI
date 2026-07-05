"""
NewsFetcher — fetches financial news from FREE RSS feeds.
No API key required. Uses feedparser + aiohttp.
"""
import asyncio
from datetime import datetime
from email.utils import parsedate_to_datetime
from typing import Any, Dict, List, Optional
from urllib.parse import quote

import feedparser
import aiohttp

from app.utils.logger import get_logger

logger = get_logger(__name__)

# 100% free RSS feeds — no API key needed
RSS_FEEDS = {
    "reuters_business": "https://feeds.reuters.com/reuters/businessNews",
    "bbc_business": "https://feeds.bbci.co.uk/news/business/rss.xml",
    "investing_com": "https://www.investing.com/rss/news.rss",
    "marketwatch": "https://feeds.marketwatch.com/marketwatch/topstories",
    "seekingalpha": "https://seekingalpha.com/feed.xml",
}

# Yahoo Finance per-ticker RSS (free)
def yahoo_rss(symbol: str) -> str:
    return f"https://feeds.finance.yahoo.com/rss/2.0/headline?s={symbol}&region=US&lang=en-US"


def _parse_date(entry: Any) -> Optional[datetime]:
    for field in ("published", "updated", "created"):
        val = getattr(entry, field, None)
        if val:
            try:
                return parsedate_to_datetime(val).replace(tzinfo=None)
            except Exception:
                pass
    return None


class NewsFetcher:
    """Fetch financial news from free RSS sources."""

    async def fetch_for_symbols(self, symbols: List[str]) -> List[Dict[str, Any]]:
        """Fetch news relevant to given symbols."""
        tasks = []

        # Per-symbol Yahoo Finance RSS
        for sym in symbols:
            tasks.append(self._fetch_rss(yahoo_rss(sym), sym))

        # General business news feeds
        for name, url in RSS_FEEDS.items():
            tasks.append(self._fetch_rss(url, None))

        results = await asyncio.gather(*tasks, return_exceptions=True)
        all_items: List[Dict[str, Any]] = []
        for r in results:
            if isinstance(r, list):
                all_items.extend(r)

        # Deduplicate by URL
        seen_urls = set()
        unique = []
        for item in all_items:
            url = item.get("url", "")
            if url and url not in seen_urls:
                seen_urls.add(url)
                unique.append(item)

        # Filter: keep only items mentioning any symbol
        symbol_set = {s.upper().replace("-USD", "").replace("-", "") for s in symbols}
        relevant = []
        for item in unique:
            title = (item.get("title") or "").upper()
            summary = (item.get("summary") or "").upper()
            text = title + " " + summary
            # Check symbol match OR general finance news
            if any(sym in text for sym in symbol_set) or item.get("symbol"):
                item["symbols"] = ",".join(
                    [s for s in symbols if s.upper().replace("-USD", "") in text]
                ) or ",".join(symbols[:3])
                relevant.append(item)

        # If no relevant found, return all general
        if not relevant:
            relevant = unique[:30]

        logger.info("news_fetcher.fetched", total=len(unique), relevant=len(relevant))
        return relevant[:50]

    async def _fetch_rss(
        self, url: str, symbol: Optional[str]
    ) -> List[Dict[str, Any]]:
        """Fetch and parse a single RSS feed."""
        try:
            loop = asyncio.get_event_loop()
            feed = await loop.run_in_executor(None, feedparser.parse, url)
            items = []
            for entry in feed.entries[:15]:
                title = getattr(entry, "title", "") or ""
                link = getattr(entry, "link", "") or ""
                summary = getattr(entry, "summary", "") or ""
                source = getattr(feed.feed, "title", url)
                pub_date = _parse_date(entry)

                items.append({
                    "title": title[:500],
                    "url": link[:1000],
                    "source": str(source)[:100],
                    "summary": summary[:1000],
                    "symbol": symbol,
                    "published_at": pub_date,
                })
            return items
        except Exception as e:
            logger.warning("news_fetcher.rss_error", url=url, error=str(e))
            return []


news_fetcher = NewsFetcher()
