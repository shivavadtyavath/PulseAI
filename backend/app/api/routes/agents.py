"""Agent pipeline routes."""
import json
from typing import List, Optional

from fastapi import APIRouter, BackgroundTasks, HTTPException, Query
from sqlalchemy import desc, select

from app.agents.orchestrator import get_pipeline_status, run_pipeline
from app.data.market_feed import market_feed
from app.models.database import AnalysisRecord, AsyncSessionLocal
from app.models.schemas import AnalyzeRequest, AnalyzeResponse

router = APIRouter(prefix="/agents", tags=["agents"])

# Track last pipeline result in memory for quick access
_last_result: Optional[dict] = None


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze(request: AnalyzeRequest):
    """
    Trigger the full LangGraph pipeline:
    Research → Vision → Analysis → Briefing
    """
    global _last_result
    symbols = request.symbols or market_feed.watchlist[:5]
    if not symbols:
        raise HTTPException(status_code=400, detail="No symbols provided")

    result = await run_pipeline(symbols)
    _last_result = result
    return AnalyzeResponse(
        status=result["status"],
        analyses=result.get("analyses", []),
        pipeline_duration_ms=result.get("pipeline_duration_ms"),
    )


@router.get("/status")
async def get_status():
    """Return current pipeline status."""
    return get_pipeline_status()


@router.get("/history")
async def get_history(limit: int = Query(20, le=100)):
    """Return past analysis records from SQLite."""
    try:
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(AnalysisRecord)
                .order_by(desc(AnalysisRecord.created_at))
                .limit(limit)
            )
            records = result.scalars().all()
            return [
                {
                    "id": r.id,
                    "symbol": r.symbol,
                    "analysis_type": r.analysis_type,
                    "trend": r.trend,
                    "sentiment": r.sentiment,
                    "confidence": r.confidence,
                    "created_at": r.created_at.isoformat() if r.created_at else None,
                    "result": json.loads(r.result_json) if r.result_json else None,
                }
                for r in records
            ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/latest")
async def get_latest():
    """Return the most recent pipeline result."""
    if _last_result is None:
        raise HTTPException(status_code=404, detail="No analysis run yet. POST /api/v1/agents/analyze first.")
    return _last_result
