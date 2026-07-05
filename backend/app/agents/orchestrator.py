"""
Agent Orchestrator — LangGraph StateGraph pipeline:
  Research → Vision → Analysis → Briefing

All agents use free Groq API + local tools.
"""
import asyncio
import json
import time
from datetime import datetime
from typing import Annotated, Any, Dict, List, Optional, TypedDict

from langgraph.graph import END, START, StateGraph

from app.agents.analysis_agent import analysis_agent
from app.agents.briefing_agent import briefing_agent
from app.agents.research_agent import research_agent
from app.agents.vision_agent import vision_agent
from app.utils.logger import get_logger

logger = get_logger(__name__)


# ── LangGraph State ───────────────────────────────────────────────────────────

class AgentState(TypedDict):
    symbols: List[str]
    research_reports: Dict[str, Any]
    vision_analyses: Dict[str, Any]
    combined_analyses: List[Dict[str, Any]]
    briefing: Optional[Dict[str, Any]]
    errors: List[str]
    started_at: float


# ── Node Functions ────────────────────────────────────────────────────────────

async def run_research(state: AgentState) -> AgentState:
    logger.info("orchestrator.research_start")
    try:
        reports = await research_agent.run(state["symbols"])
        state["research_reports"] = reports
    except Exception as e:
        logger.error("orchestrator.research_error", error=str(e))
        state["errors"].append(f"Research: {str(e)}")
        state["research_reports"] = {}
    return state


async def run_vision(state: AgentState) -> AgentState:
    logger.info("orchestrator.vision_start")
    analyses: Dict[str, Any] = {}
    # Run vision analysis concurrently for all symbols
    tasks = [vision_agent.run(sym) for sym in state["symbols"]]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    for sym, res in zip(state["symbols"], results):
        if isinstance(res, Exception):
            logger.error("orchestrator.vision_error", symbol=sym, error=str(res))
            state["errors"].append(f"Vision {sym}: {str(res)}")
            analyses[sym] = {"symbol": sym, "trend": "neutral", "signal": "hold", "confidence": 0.0, "reasoning": "Error"}
        else:
            analyses[sym] = res
    state["vision_analyses"] = analyses
    return state


async def run_analysis(state: AgentState) -> AgentState:
    logger.info("orchestrator.analysis_start")
    try:
        combined = await analysis_agent.run(
            state["research_reports"], state["vision_analyses"]
        )
        state["combined_analyses"] = combined
    except Exception as e:
        logger.error("orchestrator.analysis_error", error=str(e))
        state["errors"].append(f"Analysis: {str(e)}")
        state["combined_analyses"] = []
    return state


async def run_briefing(state: AgentState) -> AgentState:
    logger.info("orchestrator.briefing_start")
    try:
        briefing = await briefing_agent.run(state["combined_analyses"])
        state["briefing"] = briefing
    except Exception as e:
        logger.error("orchestrator.briefing_error", error=str(e))
        state["errors"].append(f"Briefing: {str(e)}")
        state["briefing"] = None
    return state


# ── Build Graph ───────────────────────────────────────────────────────────────

def build_pipeline() -> StateGraph:
    graph = StateGraph(AgentState)

    graph.add_node("research", run_research)
    graph.add_node("vision", run_vision)
    graph.add_node("analysis", run_analysis)
    graph.add_node("briefing", run_briefing)

    graph.add_edge(START, "research")
    graph.add_edge("research", "vision")
    graph.add_edge("vision", "analysis")
    graph.add_edge("analysis", "briefing")
    graph.add_edge("briefing", END)

    return graph.compile()


_pipeline = None


def get_pipeline():
    global _pipeline
    if _pipeline is None:
        _pipeline = build_pipeline()
    return _pipeline


# ── Public API ────────────────────────────────────────────────────────────────

_pipeline_status = {"status": "idle", "last_run": None, "duration_ms": None}


async def run_pipeline(symbols: List[str]) -> Dict[str, Any]:
    """
    Execute the full LangGraph pipeline for given symbols.
    Returns complete results dict.
    """
    global _pipeline_status
    _pipeline_status["status"] = "running"
    start = time.time()

    initial_state: AgentState = {
        "symbols": symbols,
        "research_reports": {},
        "vision_analyses": {},
        "combined_analyses": [],
        "briefing": None,
        "errors": [],
        "started_at": start,
    }

    pipeline = get_pipeline()
    final_state = await pipeline.ainvoke(initial_state)

    duration_ms = int((time.time() - start) * 1000)
    _pipeline_status = {
        "status": "done" if not final_state["errors"] else "partial",
        "last_run": datetime.utcnow().isoformat(),
        "duration_ms": duration_ms,
    }

    logger.info(
        "orchestrator.pipeline_done",
        symbols=symbols,
        duration_ms=duration_ms,
        errors=final_state["errors"],
    )

    return {
        "status": _pipeline_status["status"],
        "analyses": final_state["combined_analyses"],
        "briefing": final_state["briefing"],
        "errors": final_state["errors"],
        "pipeline_duration_ms": duration_ms,
    }


def get_pipeline_status() -> Dict[str, Any]:
    return dict(_pipeline_status)
