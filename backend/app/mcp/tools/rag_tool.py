"""MCP Tool: RAG knowledge base search — ChromaDB + sentence-transformers (free)."""
from typing import Any, Dict

from app.rag.pipeline import rag_pipeline
from app.rag.vector_store import vector_store
from app.utils.logger import get_logger

logger = get_logger(__name__)


async def search_knowledge_base(query: str, k: int = 5) -> Dict[str, Any]:
    """Search the RAG knowledge base for relevant context."""
    k = max(1, min(20, k))
    try:
        results = rag_pipeline.retrieve_context(query, k=k)
        chunks = [
            {"text": text, "relevance_score": round(score, 4), "source": meta.get("source", "")}
            for text, score, meta in results
        ]
        return {
            "query": query,
            "total_vectors": vector_store.total_vectors,
            "results": chunks,
            "success": True,
        }
    except Exception as exc:
        logger.error("rag_tool.error", error=str(exc))
        return {"query": query, "error": str(exc), "results": [], "success": False}
