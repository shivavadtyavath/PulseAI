"""Tests for market and briefing API routes."""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    with patch("app.data.market_feed.market_feed") as mock_feed, \
         patch("app.rag.embedder.get_model") as mock_model, \
         patch("app.rag.vector_store.vector_store") as mock_vs:

        mock_feed.start = AsyncMock()
        mock_feed.stop = AsyncMock()
        mock_feed._running = True
        mock_feed.watchlist = ["AAPL", "MSFT"]
        mock_feed.get_all_snapshots.return_value = {
            "AAPL": {"symbol": "AAPL", "price": 175.0, "change_pct": 1.5}
        }
        mock_feed.get_snapshot.return_value = {"symbol": "AAPL", "price": 175.0, "change_pct": 1.5}
        mock_model.return_value = MagicMock()
        mock_vs.total_vectors = 0

        from app.main import app
        with TestClient(app) as c:
            yield c


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_root_endpoint(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["service"] == "PulseAI"


def test_get_watchlist(client):
    response = client.get("/api/v1/market/watchlist")
    assert response.status_code == 200
    assert "watchlist" in response.json()


def test_get_all_snapshots(client):
    response = client.get("/api/v1/market/snapshot")
    assert response.status_code == 200
    assert "snapshots" in response.json()
