"""Briefing routes — generate + serve audio briefings."""
import os
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy import desc, select

from app.agents.briefing_agent import briefing_agent
from app.agents.orchestrator import run_pipeline
from app.data.market_feed import market_feed
from app.models.database import AsyncSessionLocal, BriefingRecord
from app.models.schemas import BriefingResponse, GenerateBriefingRequest

router = APIRouter(prefix="/briefing", tags=["briefing"])


@router.post("/generate", response_model=BriefingResponse)
async def generate_briefing(request: GenerateBriefingRequest):
    """
    Generate a fresh market briefing for specified (or default) symbols.
    Runs the full pipeline and returns the briefing.
    """
    symbols = request.symbols or market_feed.watchlist[:6]
    if not symbols:
        raise HTTPException(status_code=400, detail="No symbols available")

    result = await run_pipeline(symbols)
    briefing = result.get("briefing")

    if not briefing:
        raise HTTPException(status_code=500, detail="Briefing generation failed")

    return BriefingResponse(
        id=briefing.get("id"),
        title=briefing["title"],
        symbols=briefing["symbols"],
        script=briefing["script"],
        audio_available=briefing["audio_available"],
        audio_url=f"/api/v1/briefing/audio/{briefing['id']}" if briefing.get("id") else None,
        duration_seconds=briefing.get("duration_seconds"),
    )


@router.get("/latest", response_model=BriefingResponse)
async def get_latest_briefing():
    """Return the most recent briefing."""
    try:
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(BriefingRecord)
                .order_by(desc(BriefingRecord.created_at))
                .limit(1)
            )
            record = result.scalar_one_or_none()
            if not record:
                raise HTTPException(status_code=404, detail="No briefings yet. POST /api/v1/briefing/generate first.")
            return BriefingResponse(
                id=record.id,
                title=record.title,
                symbols=record.symbols,
                script=record.script,
                audio_available=record.audio_available,
                audio_url=f"/api/v1/briefing/audio/{record.id}" if record.audio_available else None,
                duration_seconds=record.duration_seconds,
                created_at=record.created_at,
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/audio/{briefing_id}")
async def stream_audio(briefing_id: int):
    """Stream the audio file for a briefing."""
    try:
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(BriefingRecord).where(BriefingRecord.id == briefing_id)
            )
            record = result.scalar_one_or_none()
            if not record:
                raise HTTPException(status_code=404, detail="Briefing not found")
            if not record.audio_path or not os.path.exists(record.audio_path):
                raise HTTPException(status_code=404, detail="Audio file not available")
            return FileResponse(
                record.audio_path,
                media_type="audio/mpeg",
                filename=os.path.basename(record.audio_path),
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history", response_model=List[BriefingResponse])
async def get_briefing_history(limit: int = Query(10, le=50)):
    """List all past briefings."""
    try:
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(BriefingRecord)
                .order_by(desc(BriefingRecord.created_at))
                .limit(limit)
            )
            records = result.scalars().all()
            return [
                BriefingResponse(
                    id=r.id,
                    title=r.title,
                    symbols=r.symbols,
                    script=r.script,
                    audio_available=r.audio_available,
                    audio_url=f"/api/v1/briefing/audio/{r.id}" if r.audio_available else None,
                    duration_seconds=r.duration_seconds,
                    created_at=r.created_at,
                )
                for r in records
            ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
