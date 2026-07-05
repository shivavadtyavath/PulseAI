"""
VisionAgent — sends candlestick chart image to Groq Vision LLM (free).
Performs visual technical analysis: trend, patterns, support/resistance.
"""
import base64
import json
from typing import Any, Dict, Optional

from groq import Groq

from app.config import settings
from app.data.chart_generator import chart_generator
from app.data.market_feed import market_feed
from app.utils.logger import get_logger

logger = get_logger(__name__)


def get_groq() -> Groq:
    return Groq(api_key=settings.groq_api_key)


class VisionAgent:
    """Analyzes candlestick charts visually using Groq Vision API (free tier)."""

    async def run(self, symbol: str) -> Dict[str, Any]:
        """
        Generate chart → send to vision LLM → return structured analysis.
        """
        logger.info("vision_agent.start", symbol=symbol)

        # 1. Fetch history
        df = market_feed.get_history(
            symbol,
            period=settings.chart_period,
            interval=settings.chart_interval,
        )

        if df is None or df.empty:
            return self._fallback(symbol, "No historical data available")

        # 2. Get technical indicators
        indicators = chart_generator.get_latest_indicators(df)

        # 3. Generate chart image
        try:
            b64_chart, _ = await chart_generator.generate(symbol, df, settings.chart_period)
        except Exception as e:
            logger.error("vision_agent.chart_error", symbol=symbol, error=str(e))
            return self._indicator_only_analysis(symbol, indicators)

        # 4. Send to Groq Vision
        analysis = await self._vision_analysis(symbol, b64_chart, indicators)
        logger.info("vision_agent.done", symbol=symbol, trend=analysis.get("trend"))
        return analysis

    async def _vision_analysis(
        self, symbol: str, b64_chart: str, indicators: Dict[str, Any]
    ) -> Dict[str, Any]:
        prompt = f"""You are an expert technical analyst. Analyze this {symbol} candlestick chart.

Current technical indicators:
- RSI: {indicators.get('rsi', 'N/A')}
- MACD: {indicators.get('macd', 'N/A')}
- Bollinger Band Upper: {indicators.get('bb_upper', 'N/A')}
- Bollinger Band Lower: {indicators.get('bb_lower', 'N/A')}
- Latest Close: {indicators.get('latest_close', 'N/A')}
- 30-day price change: {indicators.get('price_change_30d', 'N/A')}%

Analyze the chart visually and return a JSON object:
{{
  "symbol": "{symbol}",
  "trend": "bullish|bearish|neutral",
  "pattern": "name of detected candlestick/chart pattern or null",
  "support_level": estimated support price as float or null,
  "resistance_level": estimated resistance price as float or null,
  "signal": "buy|sell|hold",
  "confidence": 0.0-1.0,
  "reasoning": "2-3 sentences explaining your analysis"
}}

Return ONLY valid JSON."""

        try:
            client = get_groq()
            response = client.chat.completions.create(
                model=settings.groq_vision_model,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{b64_chart}"
                                },
                            },
                            {"type": "text", "text": prompt},
                        ],
                    }
                ],
                max_tokens=500,
                temperature=0.2,
            )
            raw = response.choices[0].message.content.strip()
            if raw.startswith("```"):
                raw = raw.split("```")[1]
                if raw.startswith("json"):
                    raw = raw[4:]
            return json.loads(raw)
        except Exception as e:
            logger.error("vision_agent.llm_error", symbol=symbol, error=str(e))
            return self._indicator_only_analysis(symbol, indicators)

    def _indicator_only_analysis(
        self, symbol: str, indicators: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Fallback: derive signal purely from RSI + price change."""
        rsi = indicators.get("rsi", 50)
        change = indicators.get("price_change_30d", 0)

        if rsi and rsi < 30:
            trend, signal = "bullish", "buy"
        elif rsi and rsi > 70:
            trend, signal = "bearish", "sell"
        elif change and change > 5:
            trend, signal = "bullish", "hold"
        elif change and change < -5:
            trend, signal = "bearish", "hold"
        else:
            trend, signal = "neutral", "hold"

        return {
            "symbol": symbol,
            "trend": trend,
            "pattern": None,
            "support_level": indicators.get("bb_lower"),
            "resistance_level": indicators.get("bb_upper"),
            "signal": signal,
            "confidence": 0.55,
            "reasoning": f"RSI={rsi}, 30d change={change}%. Analysis based on technical indicators only.",
        }

    def _fallback(self, symbol: str, reason: str) -> Dict[str, Any]:
        return {
            "symbol": symbol,
            "trend": "neutral",
            "pattern": None,
            "support_level": None,
            "resistance_level": None,
            "signal": "hold",
            "confidence": 0.0,
            "reasoning": reason,
        }


vision_agent = VisionAgent()
