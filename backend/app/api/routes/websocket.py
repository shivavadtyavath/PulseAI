"""WebSocket route — real-time market data streaming."""
import json
from datetime import datetime

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.data.market_feed import market_feed, register_ws_client, unregister_ws_client
from app.utils.logger import get_logger

router = APIRouter(tags=["websocket"])
logger = get_logger(__name__)


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    register_ws_client(websocket)
    logger.info("ws.client_connected", client=str(websocket.client))

    try:
        # Send initial snapshot immediately on connect
        snapshots = market_feed.get_all_snapshots()
        await websocket.send_text(json.dumps({
            "type": "price_update",
            "data": snapshots,
            "timestamp": datetime.utcnow().isoformat(),
        }))

        # Keep connection alive — client sends pings
        while True:
            data = await websocket.receive_text()
            # Echo back any ping/pong
            if data == "ping":
                await websocket.send_text(json.dumps({"type": "pong"}))

    except WebSocketDisconnect:
        logger.info("ws.client_disconnected")
    except Exception as e:
        logger.error("ws.error", error=str(e))
    finally:
        unregister_ws_client(websocket)
