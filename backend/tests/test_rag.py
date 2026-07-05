"""Tests for RAG pipeline."""
import pytest
from unittest.mock import MagicMock, patch


def test_rag_pipeline_ingest_returns_count():
    with patch("app.rag.pipeline.vector_store") as mock_vs:
        mock_vs.add_documents = MagicMock()
        from app.rag.pipeline import RAGPipeline
        pipeline = RAGPipeline()
        news = [
            {"title": "Apple rises", "url": "http://a.com/1", "summary": "Apple stock up 3%", "symbols": "AAPL"},
            {"title": "MSFT beats", "url": "http://a.com/2", "summary": "Microsoft earnings beat", "symbols": "MSFT"},
        ]
        count = pipeline.ingest_news_batch(news)
        assert count == 2
        mock_vs.add_documents.assert_called_once()


def test_rag_pipeline_empty_ingest():
    from app.rag.pipeline import RAGPipeline
    pipeline = RAGPipeline()
    count = pipeline.ingest_news_batch([])
    assert count == 0


def test_format_context_empty():
    from app.rag.pipeline import RAGPipeline
    pipeline = RAGPipeline()
    result = pipeline.format_context([])
    assert "No recent" in result


def test_format_context_with_results():
    from app.rag.pipeline import RAGPipeline
    pipeline = RAGPipeline()
    results = [
        ("Apple is rising strongly", 0.9, {"source": "Reuters", "title": "Apple up 3%"}),
        ("Microsoft beats earnings", 0.85, {"source": "BBC", "title": "MSFT beats"}),
    ]
    text = pipeline.format_context(results)
    assert "Apple" in text
    assert "Reuters" in text


def test_rag_retrieve_context_empty_store():
    with patch("app.rag.pipeline.vector_store") as mock_vs:
        mock_vs.search = MagicMock(return_value=[])
        from app.rag.pipeline import RAGPipeline
        pipeline = RAGPipeline()
        results = pipeline.retrieve_context("AAPL analysis", symbols=["AAPL"])
        assert results == []
