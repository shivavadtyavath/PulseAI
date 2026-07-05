"""
AnalysisAgent — combines research (text) + vision (chart) analyses
into a final investment signal using Groq LLM (free).
"""
import json
from typing import Any, Dict, List

from groq import Groq

from app.config import settings
from app.models.database import AnalysisRecord, AsyncSessionLocal
from app.utils.logger import get_logger

logger = get_logger(__name__)


def get_groq() -> Groq:
    return Groq(api_key=settings.groq_api_key)


class AnalysisAgent:
    """Synthesizes text + visual analysis into a final trading signal."""

    async def run(
        self,
        research_reports: Dict[str, Any],
        vision_analyses: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        """
        Returns list of combined analysis objects per symbol.
        """
        logger.info("analysis_agent.start", symbols=list(research_reports.keys()))
        results = []

        for symbol in research_reports:
            research = research_reports.get(symbol, {})
            vision = vision_analyses.get(symbol, {})
            combined = await self._synthesize(symbol, research, vision)
            results.append(combined)

            # Persist to SQLite
            await self._persist(symbol, combined)

        logger.info("analysis_agent.done", count=len(results))
        return results

    async def _synthesize(
        self,
        symbol: str,
        research: Dict[str, Any],
        vision: Dict[str, Any],
    ) -> Dict[str, Any]:
        prompt = f"""You are a senior portfolio manager. Synthesize the following analyses for {symbol}.

TEXT/NEWS ANALYSIS:
- Sentiment: {research.get('overall_sentiment', 'unknown')}
- News Summary: {research.get('news_summary', 'N/A')}
- Key Risks: {research.get('key_risks', [])}
- Opportunities: {research.get('opportunities', [])}
- Price Outlook: {research.get('price_outlook', 'N/A')}
- Confidence: {research.get('confidence', 0.5)}

VISUAL/CHART ANALYSIS:
- Trend: {vision.get('trend', 'unknown')}
- Pattern: {vision.get('pattern', 'none')}
- Signal: {vision.get('signal', 'hold')}
- Support: {vision.get('support_level', 'N/A')}
- Resistance: {vision.get('resistance_level', 'N/A')}
- Reasoning: {vision.get('reasoning', 'N/A')}
- Confidence: {vision.get('confidence', 0.5)}

Synthesize both and return a JSON object:
{{
  "symbol": "{symbol}",
  "final_signal": "buy|sell|hold",
  "final_confidence": 0.0-1.0,
  "summary": "3-4 sentence synthesis combining both analyses",
  "vision": {{
    "symbol": "{symbol}",
    "trend": "...",
    "pattern": null,
    "support_level": null,
    "resistance_level": null,
    "signal": "...",
    "confidence": 0.0,
    "reasoning": "..."
  }},
  "text": {{
    "symbol": "{symbol}",
    "overall_sentiment": "...",
    "key_risks": [],
    "opportunities": [],
    "price_outlook": "...",
    "confidence": 0.0,
    "news_summary": "..."
  }}
}}

Return ONLY valid JSON."""

        try:
            client = get_groq()
            response = client.chat.completions.create(
                model=settings.groq_analysis_model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=700,
                temperature=0.2,
            )
            raw = response.choices[0].message.content.strip()
            if raw.startswith("```"):
                raw = raw.split("```")[1]
                if raw.startswith("json"):
                    raw = raw[4:]
            result = json.loads(raw)
            # Ensure nested objects exist
            if "vision" not in result:
                result["vision"] = vision
            if "text" not in result:
                result["text"] = research
            return result
        except Exception as e:
            logger.error("analysis_agent.llm_error", symbol=symbol, error=str(e))
            # Fallback: merge signals
            text_conf = research.get("confidence", 0.5)
            vision_conf = vision.get("confidence", 0.5)
            avg_conf = (text_conf + vision_conf) / 2

            # Simple signal merge
            signals = [research.get("overall_sentiment", "neutral"), vision.get("signal", "hold")]
            if signals.count("buy") > signals.count("sell"):
                final = "buy"
            elif signals.count("sell") > signals.count("buy"):
                final = "sell"
            else:
                final = "hold"

            return {
                "symbol": symbol,
                "final_signal": final,
                "final_confidence": round(avg_conf, 2),
                "summary": research.get("news_summary", "Analysis unavailable."),
                "vision": vision,
                "text": research,
            }

    async def _persist(self, symbol: str, combined: Dict[str, Any]) -> None:
        try:
            async with AsyncSessionLocal() as session:
                record = AnalysisRecord(
                    symbol=symbol,
                    analysis_type="combined",
                    trend=combined.get("vision", {}).get("trend"),
                    sentiment=combined.get("text", {}).get("overall_sentiment"),
                    confidence=combined.get("final_confidence"),
                    result_json=json.dumps(combined),
                )
                session.add(record)
                await session.commit()
        except Exception as e:
            logger.error("analysis_agent.persist_error", symbol=symbol, error=str(e))


analysis_agent = AnalysisAgent()
