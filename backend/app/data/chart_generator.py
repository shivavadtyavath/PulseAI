"""
ChartGenerator — generates dark-theme candlestick charts with technical
indicators using mplfinance + pandas-ta (both free/open-source).
Returns base64-encoded PNG for direct embedding in API responses.
"""
import asyncio
import base64
import io
import os
from datetime import datetime
from typing import Any, Dict, Optional, Tuple

import matplotlib
matplotlib.use("Agg")  # non-interactive backend
import matplotlib.pyplot as plt
import mplfinance as mpf
import pandas as pd
import pandas_ta as ta
import numpy as np

from app.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

os.makedirs(settings.charts_dir, exist_ok=True)

# Custom dark style for mplfinance
DARK_STYLE = mpf.make_mpf_style(
    base_mpf_style="nightclouds",
    marketcolors=mpf.make_marketcolors(
        up="#00ff88",
        down="#ff4466",
        edge={"up": "#00ff88", "down": "#ff4466"},
        wick={"up": "#00ff88", "down": "#ff4466"},
        volume={"up": "#00aa55", "down": "#aa2233"},
    ),
    facecolor="#0d1117",
    figcolor="#0d1117",
    gridcolor="#1e2937",
    gridstyle="--",
    gridaxis="both",
    y_on_right=True,
)


class ChartGenerator:
    """Generates candlestick charts with RSI, MACD, Bollinger Bands."""

    async def generate(
        self,
        symbol: str,
        df: pd.DataFrame,
        period: str = "3mo",
    ) -> Tuple[str, str]:
        """
        Generate chart for symbol.
        Returns (base64_png_string, file_path).
        """
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None, self._sync_generate, symbol, df, period
        )
        return result

    def _sync_generate(
        self, symbol: str, df: pd.DataFrame, period: str
    ) -> Tuple[str, str]:
        if df is None or df.empty:
            raise ValueError(f"No data available for {symbol}")

        # Ensure correct column names for mplfinance
        df = df.rename(columns={
            "Open": "Open", "High": "High", "Low": "Low",
            "Close": "Close", "Volume": "Volume",
        })
        df.index = pd.DatetimeIndex(df.index)

        # ── Technical Indicators ──────────────────────────────────────────
        # Bollinger Bands
        bb = ta.bbands(df["Close"], length=20)
        if bb is not None and not bb.empty:
            df["BB_upper"] = bb.iloc[:, 0]
            df["BB_mid"] = bb.iloc[:, 1]
            df["BB_lower"] = bb.iloc[:, 2]

        # RSI
        rsi = ta.rsi(df["Close"], length=14)

        # MACD
        macd_df = ta.macd(df["Close"])

        # ── Build addplot panels ──────────────────────────────────────────
        apds = []

        # Bollinger Bands overlay on price
        if "BB_upper" in df.columns:
            apds.append(mpf.make_addplot(df["BB_upper"], color="#4a9eff", linestyle="--", width=0.8))
            apds.append(mpf.make_addplot(df["BB_mid"], color="#888888", linestyle="--", width=0.6))
            apds.append(mpf.make_addplot(df["BB_lower"], color="#4a9eff", linestyle="--", width=0.8))

        # RSI panel
        if rsi is not None and not rsi.empty:
            apds.append(mpf.make_addplot(
                rsi, panel=2, color="#ffaa00", width=1.2,
                ylabel="RSI", ylim=(0, 100),
            ))
            # Overbought/oversold lines
            apds.append(mpf.make_addplot(
                pd.Series(70, index=df.index), panel=2,
                color="#ff4466", linestyle="--", width=0.6,
            ))
            apds.append(mpf.make_addplot(
                pd.Series(30, index=df.index), panel=2,
                color="#00ff88", linestyle="--", width=0.6,
            ))

        # MACD panel
        if macd_df is not None and not macd_df.empty:
            macd_col = [c for c in macd_df.columns if "MACD_" in c and "MACDs" not in c and "MACDh" not in c]
            signal_col = [c for c in macd_df.columns if "MACDs_" in c]
            hist_col = [c for c in macd_df.columns if "MACDh_" in c]

            if macd_col:
                apds.append(mpf.make_addplot(
                    macd_df[macd_col[0]], panel=3, color="#4a9eff", width=1.0, ylabel="MACD",
                ))
            if signal_col:
                apds.append(mpf.make_addplot(
                    macd_df[signal_col[0]], panel=3, color="#ff8800", width=1.0,
                ))

        # ── Plot ─────────────────────────────────────────────────────────
        fig, axes = mpf.plot(
            df,
            type="candle",
            style=DARK_STYLE,
            title=f"\n{symbol} — {period}",
            volume=True,
            addplot=apds if apds else None,
            panel_ratios=(4, 1, 1.5, 1.5) if rsi is not None else (4, 1),
            figsize=(14, 10),
            returnfig=True,
            tight_layout=True,
        )

        # Style title
        axes[0].set_title(
            f"{symbol}  |  {period}  |  PulseAI",
            color="white", fontsize=13, pad=10,
        )

        # ── Save to buffer (base64) ───────────────────────────────────────
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=120, bbox_inches="tight",
                    facecolor="#0d1117")
        plt.close(fig)
        buf.seek(0)
        b64 = base64.b64encode(buf.read()).decode("utf-8")

        # ── Save to disk ──────────────────────────────────────────────────
        ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        filename = f"{symbol}_{ts}.png"
        filepath = os.path.join(settings.charts_dir, filename)
        with open(filepath, "wb") as f:
            buf.seek(0)
            f.write(buf.read())

        return b64, filepath

    def get_latest_indicators(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Return latest technical indicator values as a dict."""
        if df is None or df.empty:
            return {}
        try:
            close = df["Close"]
            rsi_val = ta.rsi(close, length=14)
            macd_df = ta.macd(close)
            bb = ta.bbands(close, length=20)

            result: Dict[str, Any] = {}

            if rsi_val is not None and not rsi_val.empty:
                result["rsi"] = round(float(rsi_val.iloc[-1]), 2)

            if macd_df is not None and not macd_df.empty:
                macd_col = [c for c in macd_df.columns if "MACD_" in c and "MACDs" not in c and "MACDh" not in c]
                if macd_col:
                    result["macd"] = round(float(macd_df[macd_col[0]].iloc[-1]), 4)

            if bb is not None and not bb.empty:
                result["bb_upper"] = round(float(bb.iloc[-1, 0]), 4)
                result["bb_mid"] = round(float(bb.iloc[-1, 1]), 4)
                result["bb_lower"] = round(float(bb.iloc[-1, 2]), 4)

            result["latest_close"] = round(float(close.iloc[-1]), 4)
            result["price_change_30d"] = round(
                float((close.iloc[-1] - close.iloc[0]) / close.iloc[0] * 100), 2
            )
            return result
        except Exception as e:
            logger.warning("chart_generator.indicators_error", error=str(e))
            return {}


chart_generator = ChartGenerator()
