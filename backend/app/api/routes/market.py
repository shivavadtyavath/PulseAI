"""Market data routes — all backed by yfinance (free)."""
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query

from app.data.chart_generator import chart_generator
from app.data.market_feed import market_feed
from app.models.schemas import ChartResponse, HistoryPoint, MarketSnapshotSchema

router = APIRouter(prefix="/market", tags=["market"])


@router.get("/snapshot", response_model=dict)
async def get_all_snapshots():
    """Return latest prices for all watchlist symbols."""
    return {"snapshots": market_feed.get_all_snapshots(), "watchlist": market_feed.watchlist}


@router.get("/snapshot/{symbol}", response_model=MarketSnapshotSchema)
async def get_snapshot(symbol: str):
    """Return latest price data for a single symbol."""
    symbol = symbol.upper()
    snap = market_feed.get_snapshot(symbol)
    if not snap:
        raise HTTPException(status_code=404, detail=f"No data for {symbol}. Market may be closed.")
    return snap


@router.get("/history/{symbol}", response_model=List[HistoryPoint])
async def get_history(
    symbol: str,
    period: str = Query("3mo", description="1mo|3mo|6mo|1y|2y"),
    interval: str = Query("1d", description="1d|1wk|1mo"),
):
    """Return OHLCV history for charting."""
    symbol = symbol.upper()
    try:
        df = market_feed.get_history(symbol, period=period, interval=interval)
        if df is None or df.empty:
            raise HTTPException(status_code=404, detail=f"No history for {symbol}")
        records = []
        for idx, row in df.iterrows():
            records.append(HistoryPoint(
                date=str(idx.date()),
                open=round(float(row["Open"]), 4),
                high=round(float(row["High"]), 4),
                low=round(float(row["Low"]), 4),
                close=round(float(row["Close"]), 4),
                volume=float(row["Volume"]),
            ))
        return records
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/chart/{symbol}", response_model=ChartResponse)
async def get_chart(
    symbol: str,
    period: str = Query("3mo"),
    interval: str = Query("1d"),
):
    """Generate and return base64 candlestick chart with indicators."""
    symbol = symbol.upper()
    try:
        df = market_feed.get_history(symbol, period=period, interval=interval)
        if df is None or df.empty:
            raise HTTPException(status_code=404, detail=f"No data for {symbol}")

        b64, _ = await chart_generator.generate(symbol, df, period)
        indicators = chart_generator.get_latest_indicators(df)

        return ChartResponse(
            symbol=symbol,
            period=period,
            interval=interval,
            chart_base64=b64,
            indicators=indicators,
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/watchlist")
async def get_watchlist():
    return {"watchlist": market_feed.watchlist}


@router.post("/watchlist")
async def add_to_watchlist(symbol: str):
    symbol = symbol.upper()
    market_feed.add_to_watchlist(symbol)
    return {"message": f"Added {symbol} to watchlist", "watchlist": market_feed.watchlist}
