"""
MarketAgent — fetches OHLCV data and computes technical indicators.
Uses yfinance (FREE, no API key) + pandas-ta (FREE, open source).
"""
import asyncio
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
import pandas_ta as ta
import yfinance as yf

from app.utils.logger import get_logger

logger = get_logger(__name__)


def _safe(v) -> Optional[float]:
    """Return None if value is NaN/Inf, else round to 4 decimal places."""
    try:
        if v is None or np.isnan(v) or np.isinf(v):
            return None
        return round(float(v), 4)
    except Exception:
        return None


class MarketAgent:
    """
    Fetches real OHLCV data and computes technical indicators.
    Uses yfinance only — completely free, no API key needed.
    """

    async def analyze(
        self, symbols: List[str], period: str = "3mo"
    ) -> Dict[str, Dict[str, Any]]:
        loop = asyncio.get_event_loop()
        results: Dict[str, Dict[str, Any]] = {}
        for symbol in symbols:
            try:
                md = await loop.run_in_executor(None, self._analyze_symbol, symbol, period)
                if md:
                    results[symbol] = md
            except Exception as exc:
                logger.error("market_agent.error", symbol=symbol, error=str(exc))
        return results

    def _analyze_symbol(self, symbol: str, period: str) -> Optional[Dict[str, Any]]:
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period=period, interval="1d", auto_adjust=True)
        if hist.empty:
            return None
        hist.dropna(inplace=True)

        info = ticker.fast_info
        price = float(getattr(info, "last_price", None) or hist["Close"].iloc[-1])
        prev_close = float(getattr(info, "previous_close", None) or
                          (hist["Close"].iloc[-2] if len(hist) > 1 else price))
        change_pct = round(((price - prev_close) / prev_close) * 100, 2) if prev_close else 0.0

        indicators = self._calculate_indicators(hist)
        return {
            "symbol": symbol,
            "price": round(price, 4),
            "change_pct": change_pct,
            "indicators": indicators,
            "history_rows": len(hist),
        }

    def _calculate_indicators(self, df: pd.DataFrame) -> Dict[str, Any]:
        close = df["Close"]
        high = df["High"]
        low = df["Low"]

        # RSI
        rsi_s = ta.rsi(close, length=14)
        rsi = _safe(rsi_s.iloc[-1]) if rsi_s is not None and not rsi_s.empty else None

        # MACD
        macd_df = ta.macd(close)
        macd = macd_signal = None
        if macd_df is not None and not macd_df.empty:
            mc = [c for c in macd_df.columns if "MACD_" in c and "MACDs" not in c and "MACDh" not in c]
            sc = [c for c in macd_df.columns if "MACDs_" in c]
            if mc:
                macd = _safe(macd_df[mc[0]].iloc[-1])
            if sc:
                macd_signal = _safe(macd_df[sc[0]].iloc[-1])

        # Bollinger Bands
        bb = ta.bbands(close, length=20)
        bb_upper = bb_mid = bb_lower = None
        if bb is not None and not bb.empty:
            uc = [c for c in bb.columns if "BBU" in c]
            mc2 = [c for c in bb.columns if "BBM" in c]
            lc = [c for c in bb.columns if "BBL" in c]
            if uc:
                bb_upper = _safe(bb[uc[0]].iloc[-1])
            if mc2:
                bb_mid = _safe(bb[mc2[0]].iloc[-1])
            if lc:
                bb_lower = _safe(bb[lc[0]].iloc[-1])

        # SMA 20 / 50
        sma20_s = ta.sma(close, length=20)
        sma50_s = ta.sma(close, length=50)
        sma20 = _safe(sma20_s.iloc[-1]) if sma20_s is not None else None
        sma50 = _safe(sma50_s.iloc[-1]) if sma50_s is not None else None

        # ATR
        atr_s = ta.atr(high, low, close, length=14)
        atr = _safe(atr_s.iloc[-1]) if atr_s is not None else None

        return {
            "rsi": rsi,
            "macd": macd,
            "macd_signal": macd_signal,
            "bb_upper": bb_upper,
            "bb_mid": bb_mid,
            "bb_lower": bb_lower,
            "sma_20": sma20,
            "sma_50": sma50,
            "atr": atr,
            "latest_close": _safe(float(close.iloc[-1])),
            "price_change_30d": _safe(
                float((close.iloc[-1] - close.iloc[0]) / close.iloc[0] * 100)
                if len(close) > 1 else 0.0
            ),
        }


market_agent = MarketAgent()
