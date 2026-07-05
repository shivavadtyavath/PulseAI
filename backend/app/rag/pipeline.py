"""
RAG Pipeline — ingest news → embed → store in ChromaDB → retrieve context.
"""
import hashlib
from typing import Any, Dict, List, Optional, Tuple

from app.rag.vector_store import vector_store
from app.utils.logger import get_logger

logger = get_logger(__name__)


class RAGPipeline:
    """Orchestrates ingestion and retrieval of market news."""

    def ingest_news_batch(self, news_items: List[Dict[str, Any]]) -> int:
        """
        Embed and store a batch of news items into ChromaDB.
        Returns number of new items indexed.
        """
        if not news_items:
            return 0

        texts, metadatas, ids = [], [], []
        for item in news_items:
            title = item.get("title", "")
            summary = item.get("summary", "") or ""
            url = item.get("url", "")
            if not title:
                continue

            # Combine title + summary as document text
            doc_text = f"{title}\n{summary}".strip()

            # Stable ID from URL hash
            doc_id = hashlib.md5(url.encode()).hexdigest() if url else hashlib.md5(doc_text.encode()).hexdigest()

            meta = {
                "title": title[:200],
                "url": url[:500],
                "source": str(item.get("source", ""))[:100],
                "symbols": str(item.get("symbols", ""))[:200],
            }
            if item.get("published_at"):
                meta["published_at"] = str(item["published_at"])

            texts.append(doc_text)
            metadatas.append(meta)
            ids.append(doc_id)

        vector_store.add_documents(texts, metadatas, ids)
        logger.info("rag.ingest_complete", count=len(texts))
        return len(texts)

    def retrieve_context(
        self,
        query: str,
        symbols: Optional[List[str]] = None,
        k: int = 5,
    ) -> List[Tuple[str, float, Dict]]:
        """
        Retrieve top-k relevant news chunks for a query.
        Optionally filter by symbols.
        """
        results = vector_store.search(query, n_results=k)
        if not results:
            return []

        # If symbols provided, re-rank: symbol matches get a bonus
        if symbols:
            sym_set = {s.upper() for s in symbols}
            boosted = []
            for text, score, meta in results:
                meta_syms = (meta.get("symbols") or "").upper()
                boost = 0.1 if any(s in meta_syms for s in sym_set) else 0.0
                boosted.append((text, round(score + boost, 4), meta))
            results = sorted(boosted, key=lambda x: x[1], reverse=True)

        return results[:k]

    def format_context(self, results: List[Tuple[str, float, Dict]]) -> str:
        """Format retrieval results into a clean context string for the LLM."""
        if not results:
            return "No recent news context available."
        parts = []
        for i, (text, score, meta) in enumerate(results, 1):
            source = meta.get("source", "Unknown")
            title = meta.get("title", "")
            parts.append(f"[{i}] Source: {source}\n{title}\n{text[:400]}")
        return "\n\n".join(parts)


rag_pipeline = RAGPipeline()
