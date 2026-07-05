"""Tests for agent pipeline (mocked Groq responses)."""
import json
import pytest
from unittest.mock import AsyncMock, MagicMock, patch


@pytest.mark.asyncio
async def test_research_agent_returns_dict():
    mock_response = {
        "symbol": "AAPL",
        "overall_sentiment": "bullish",
        "news_summary": "Apple reported strong earnings.",
        "key_risks": ["Supply chain"],
        "opportunities": ["AI expansion"],
        "price_outlook": "Upward trend expected",
        "confidence": 0.75,
    }

    with patch("app.agents.research_agent.news_fetcher") as mock_nf, \
         patch("app.agents.research_agent.rag_pipeline") as mock_rag, \
         patch("app.agents.research_agent.get_groq") as mock_groq:

        mock_nf.fetch_for_symbols = AsyncMock(return_value=[
            {"title": "Apple beats earnings", "url": "http://test.com/1", "summary": "...", "symbols": "AAPL"}
        ])
        mock_rag.ingest_news_batch = MagicMock(return_value=1)
        mock_rag.retrieve_context = MagicMock(return_value=[])
        mock_rag.format_context = MagicMock(return_value="")

        mock_completion = MagicMock()
        mock_completion.choices[0].message.content = json.dumps(mock_response)
        mock_groq.return_value.chat.completions.create = MagicMock(return_value=mock_completion)

        from app.agents.research_agent import ResearchAgent
        agent = ResearchAgent()
        result = await agent.run(["AAPL"])

        assert "AAPL" in result
        assert result["AAPL"]["overall_sentiment"] == "bullish"


@pytest.mark.asyncio
async def test_vision_agent_fallback_on_no_data():
    with patch("app.agents.vision_agent.market_feed") as mock_feed:
        import pandas as pd
        mock_feed.get_history = MagicMock(return_value=pd.DataFrame())

        from app.agents.vision_agent import VisionAgent
        agent = VisionAgent()
        result = await agent.run("AAPL")

        assert result["symbol"] == "AAPL"
        assert result["signal"] in ("buy", "sell", "hold")


@pytest.mark.asyncio
async def test_briefing_agent_generates_script():
    mock_analyses = [
        {"symbol": "AAPL", "final_signal": "buy", "final_confidence": 0.8, "summary": "Strong performance."}
    ]

    with patch("app.agents.briefing_agent.get_groq") as mock_groq, \
         patch("app.agents.briefing_agent.edge_tts") as mock_tts, \
         patch("app.agents.briefing_agent.AsyncSessionLocal") as mock_session:

        mock_completion = MagicMock()
        mock_completion.choices[0].message.content = "Good morning, traders. AAPL shows strong buy signal."
        mock_groq.return_value.chat.completions.create = MagicMock(return_value=mock_completion)

        mock_comm = AsyncMock()
        mock_tts.Communicate.return_value = mock_comm

        mock_ctx = AsyncMock()
        mock_ctx.__aenter__ = AsyncMock(return_value=mock_ctx)
        mock_ctx.__aexit__ = AsyncMock(return_value=None)
        mock_ctx.add = MagicMock()
        mock_ctx.commit = AsyncMock()
        mock_ctx.refresh = AsyncMock()
        mock_record = MagicMock()
        mock_record.id = 1
        mock_session.return_value = mock_ctx

        from app.agents.briefing_agent import BriefingAgent
        agent = BriefingAgent()
        script = await agent._generate_script(mock_analyses)

        assert len(script) > 10
        assert "AAPL" in script or "trader" in script.lower()
