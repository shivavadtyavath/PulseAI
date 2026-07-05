"""
ResearchAgent — fetches news + retrieves RAG context for symbols.
Uses Groq LLM (free) to generate structured research reports.
"""
import json
from typing import Any, Dict, List

from groq import Groq

from app.config import settings
from app.data.news_fetcher import news_fetcher
from app.rag.pipeline import rag_pipeline
from app.utils.logger import get_logger

logger = get_logger(__name__)

_groq_client: Groq = None


def get_groq() -> Groq:
    global _groq_client
    if _groq_client is None:
        _groq_client = Groq(api_key=settings.groq_api_key)
    return _groq_client


class ResearchAgent:
    """Fetches and analyzes news for a list of market symbols."""

    async def run(self, symbols: List[str]) -> Dict[str, Any]:
        """
        Returns a dict: {symbol: {news_summary, sentiment, key_points, context_chunks}}
        """
        logger.info("research_agent.start", symbols=symbols)

        # 1. Fetch news
        news_items = await news_fetcher.fetch_for_symbols(symbols)

        # 2. Ingest into RAG
        rag_pipeline.ingest_news_batch(news_items)

        # 3. Per-symbol research
        reports: Dict[str, Any] = {}
        for symbol in symbols:
            report = await self._analyze_symbol(symbol, news_items)
            reports[symbol] = report

        logger.info("research_agent.done", symbols=symbols)
        return reports

    async def _analyze_symbol(
        self, symbol: str, news_items: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        # Filter news for this symbol
        relevant_news = [
            n for n in news_items
            if symbol.upper().replace("-USD", "") in (n.get("symbols") or "").upper()
            or symbol.upper().replace("-USD", "") in (n.get("title") or "").upper()
        ][:8]

        # RAG retrieval
        context_results = rag_pipeline.retrieve_context(
            f"{symbol} stock market analysis price movement", symbols=[symbol], k=5
        )
        context_text = rag_pipeline.format_context(context_results)

        # Build prompt
        news_text = "\n".join(
            f"- {n.get('title', '')}: {(n.get('summary') or '')[:200]}"
            for n in relevant_news
        ) or "No specific news found."

        prompt = f"""You are a senior financial analyst. Analyze {symbol} based on the following news.

RECENT NEWS:
{news_text}

ADDITIONAL CONTEXT:
{context_text}

Return a JSON object with these exact keys:
{{
  "symbol": "{symbol}",
  "overall_sentiment": "bullish|bearish|neutral",
  "news_summary": "2-3 sentence summary of what's happening",
  "key_risks": ["risk1", "risk2"],
  "opportunities": ["opp1", "opp2"],
  "price_outlook": "short description of price direction",
  "confidence": 0.0-1.0
}}

Return ONLY valid JSON, no markdown, no extra text."""

        try:
            client = get_groq()
            response = client.chat.completions.create(
                model=settings.groq_fast_model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=600,
                temperature=0.3,
            )
            raw = response.choices[0].message.content.strip()
            # Clean potential markdown code blocks
            if raw.startswith("```"):
                raw = raw.split("```")[1]
                if raw.startswith("json"):
                    raw = raw[4:]
            return json.loads(raw)
        except Exception as e:
            logger.error("research_agent.llm_error", symbol=symbol, error=str(e))
            return {
                "symbol": symbol,
                "overall_sentiment": "neutral",
                "news_summary": "Unable to fetch analysis at this time.",
                "key_risks": [],
                "opportunities": [],
                "price_outlook": "Unknown",
                "confidence": 0.3,
            }


research_agent = ResearchAgent()
