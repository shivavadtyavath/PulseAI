"""
Vector Store — ChromaDB (local persistent, no server needed, 100% free).
"""
import os
from typing import Any, Dict, List, Optional, Tuple

import chromadb
from chromadb.config import Settings as ChromaSettings

from app.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

os.makedirs(settings.chroma_persist_dir, exist_ok=True)


class VectorStore:
    """ChromaDB-backed vector store for news and market context."""

    COLLECTION_NAME = "market_news"

    def __init__(self):
        self._client = chromadb.PersistentClient(
            path=settings.chroma_persist_dir,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self._collection = self._client.get_or_create_collection(
            name=self.COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )
        logger.info(
            "vector_store.initialized",
            collection=self.COLLECTION_NAME,
            size=self._collection.count(),
        )

    def add_documents(
        self,
        texts: List[str],
        metadatas: List[Dict[str, Any]],
        ids: List[str],
    ) -> None:
        """Add documents to the collection. Skips duplicates by ID."""
        if not texts:
            return
        # Filter out existing IDs
        existing = set()
        try:
            result = self._collection.get(ids=ids)
            existing = set(result["ids"])
        except Exception:
            pass

        new_texts, new_metas, new_ids = [], [], []
        for t, m, i in zip(texts, metadatas, ids):
            if i not in existing:
                new_texts.append(t)
                new_metas.append(m)
                new_ids.append(i)

        if not new_texts:
            return

        # ChromaDB uses its own default embedding function unless we provide one.
        # We use sentence-transformers manually and pass embeddings directly.
        from app.rag.embedder import embed_texts
        embeddings = embed_texts(new_texts).tolist()

        self._collection.add(
            documents=new_texts,
            embeddings=embeddings,
            metadatas=new_metas,
            ids=new_ids,
        )
        logger.info("vector_store.added", count=len(new_texts))

    def search(
        self, query: str, n_results: int = 5, where: Optional[Dict] = None
    ) -> List[Tuple[str, float, Dict]]:
        """
        Search vector store.
        Returns list of (text, score, metadata).
        """
        from app.rag.embedder import embed_query
        query_embedding = embed_query(query).tolist()

        try:
            results = self._collection.query(
                query_embeddings=[query_embedding],
                n_results=min(n_results, max(1, self._collection.count())),
                where=where,
                include=["documents", "distances", "metadatas"],
            )
            docs = results["documents"][0] if results["documents"] else []
            distances = results["distances"][0] if results["distances"] else []
            metas = results["metadatas"][0] if results["metadatas"] else []

            # Convert cosine distance → similarity score (0-1)
            return [
                (doc, round(1 - dist, 4), meta)
                for doc, dist, meta in zip(docs, distances, metas)
            ]
        except Exception as e:
            logger.error("vector_store.search_error", error=str(e))
            return []

    @property
    def total_vectors(self) -> int:
        return self._collection.count()


vector_store = VectorStore()
