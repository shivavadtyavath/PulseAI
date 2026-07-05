"""
PulseAI MCP Server — exposes market intelligence tools via Model Context Protocol.
Run standalone: python -m app.mcp.server
"""
import asyncio
import json
import sys

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool

from app.data.market_feed import market_feed
from app.utils.logger import get_logger

logger = get_logger(__name__)

server = Server("pulseai-mcp")


@server.list_tools()
async def list_tools():
    return [
        Tool(
            name="get_market_data",
            description="Get current price and market data for a stock or crypto symbol",
            inputSchema={
                "type": "object",
                "properties": {
                    "symbol": {"type": "string", "description": "Ticker symbol, e.g. AAPL, BTC-USD"}
                },
                "required": ["symbol"],
            },
        ),
        Tool(
            name="get_watchlist",
            description="Get all symbols in the current PulseAI watchlist with their latest prices",
            inputSchema={"type": "object", "properties": {}},
        ),
        Tool(
            name="get_market_summary",
            description="Get a summary of current market conditions across the watchlist",
            inputSchema={"type": "object", "properties": {}},
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict):
    if name == "get_market_data":
        symbol = arguments.get("symbol", "").upper()
        snap = market_feed.get_snapshot(symbol)
        if not snap:
            return [TextContent(type="text", text=f"No data available for {symbol}")]
        return [TextContent(type="text", text=json.dumps(snap, indent=2))]

    elif name == "get_watchlist":
        snapshots = market_feed.get_all_snapshots()
        return [TextContent(type="text", text=json.dumps(snapshots, indent=2))]

    elif name == "get_market_summary":
        snapshots = market_feed.get_all_snapshots()
        if not snapshots:
            return [TextContent(type="text", text="No market data available yet.")]

        gainers = sorted(
            [(s, d) for s, d in snapshots.items() if d.get("change_pct") and d["change_pct"] > 0],
            key=lambda x: x[1]["change_pct"],
            reverse=True,
        )[:3]
        losers = sorted(
            [(s, d) for s, d in snapshots.items() if d.get("change_pct") and d["change_pct"] < 0],
            key=lambda x: x[1]["change_pct"],
        )[:3]

        summary = {
            "total_symbols": len(snapshots),
            "top_gainers": [{"symbol": s, "change_pct": d["change_pct"]} for s, d in gainers],
            "top_losers": [{"symbol": s, "change_pct": d["change_pct"]} for s, d in losers],
        }
        return [TextContent(type="text", text=json.dumps(summary, indent=2))]

    return [TextContent(type="text", text=f"Unknown tool: {name}")]


async def main():
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
