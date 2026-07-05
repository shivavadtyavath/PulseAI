"""
MarketFeed — real-time price fetching using yfinance (completely free).
Runs as an async background task, broadcasts via WebSocket.
"""
import asyncio
import json
from datetime import datetime
from typing import Any, Dict, List, Optional, Set

import yfinance as yf
import pandas as pd

from app.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Global WebSocket clients registry (populated by ws route)
_ws_clients: Set = set()


def register_ws_client(ws) -> None:
    _ws_clients.add(ws)


def unregister_ws_client(ws) -> None:
    _ws_clients.discard(ws)


class MarketFeed:
    """Fetches live market data via yfinance and caches latest snapshots."""

    def __init__(self):
        self._running = False
        self._task: Optional[asyncio.Task] = None
        self._watchlist: List[str] = list(settings.default_watchlist)
        self._cache: Dict[str, Dict[str, Any]] = {}

    async def start(self) -> None:
        self._running = True
        self._task = asyncio.create_task(self._feed_loop())
        logger.info("market_feed.started", watchlist=self._watchlist)

    async def stop(self) -> None:
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        logger.info("market_feed.stopped")

    async def _feed_loop(self) -> None:
        while self._running:
            try:
                await self._fetch_all()
                await self._broadcast_prices()
            except Exception as exc:
                logger.error("market_feed.loop_error", error=str(exc))
            await asyncio.sleep(settings.price_update_interval)

    async def _fetch_all(self) -> None:
        """Fetch latest prices for all watchlist symbols using yfinance."""
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, self._sync_fetch)

    def _sync_fetch(self) -> None:
        """Synchronous yfinance fetch (run in thread pool)."""
        try:
            tickers = yf.Tickers(" ".join(self._watchlist))
            for symbol in self._watchlist:
                try:
                    ticker = tickers.tickers.get(symbol)
                    if ticker is None:
                        ticker = yf.Ticker(symbol)
                    info = ticker.fast_info
                    hist = ticker.history(period="2d", interval="1d")

                    price = getattr(info, "last_price", None) or getattr(info, "regularMarketPrice", None)
                    if price is None and not hist.empty:
                        price = float(hist["Close"].iloc[-1])

                    prev_close = getattr(info, "previous_close", None)
                    if prev_close is None and len(hist) >= 2:
                        prev_close = float(hist["Close"].iloc[-2])

                    change_pct = None
                    if price and prev_close and prev_close != 0:
                        change_pct = round(((price - prev_close) / prev_close) * 100, 2)

                    self._cache[symbol] = {
                        "symbol": symbol,
                        "price": round(price, 4) if price else 0.0,
                        "open_price": round(float(hist["Open"].iloc[-1]), 4) if not hist.empty else None,
                        "high": round(float(hist["High"].iloc[-1]), 4) if not hist.empty else None,
                        "low": round(float(hist["Low"].iloc[-1]), 4) if not hist.empty else None,
                        "volume": float(hist["Volume"].iloc[-1]) if not hist.empty else None,
                        "change_pct": change_pct,
                        "market_cap": getattr(info, "market_cap", None),
                        "timestamp": datetime.utcnow().isoformat(),
                    }
                except Exception as e:
                    logger.warning("market_feed.symbol_error", symbol=symbol, error=str(e))
        except Exception as e:
            logger.error("market_feed.fetch_error", error=str(e))

    async def _broadcast_prices(self) -> None:
        """Broadcast price update to all connected WebSocket clients."""
        if not _ws_clients:
            return
        message = json.dumps({
            "type": "price_update",
            "data": self._cache,
            "timestamp": datetime.utcnow().isoformat(),
        })
        dead = set()
        for ws in list(_ws_clients):
            try:
                await ws.send_text(message)
            except Exception:
                dead.add(ws)
        for ws in dead:
            _ws_clients.discard(ws)

    def get_snapshot(self, symbol: str) -> Optional[Dict[str, Any]]:
        return self._cache.get(symbol.upper())

    def get_all_snapshots(self) -> Dict[str, Dict[str, Any]]:
        return dict(self._cache)

    def get_history(self, symbol: str, period: str = "3mo", interval: str = "1d") -> pd.DataFrame:
        """Fetch OHLCV history for a symbol — used by chart generator."""
        ticker = yf.Ticker(symbol)
        df = ticker.history(period=period, interval=interval)
        return df

    def add_to_watchlist(self, symbol: str) -> None:
        symbol = symbol.upper()
        if symbol not in self._watchlist:
            self._watchlist.append(symbol)

    @property
    def watchlist(self) -> List[str]:
        return list(self._watchlist)


market_feed = MarketFeed()
