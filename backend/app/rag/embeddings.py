"""
Embeddings wrapper — uses local sentence-transformers (FREE, no API key).
This module is kept for backwards compatibility.
Full implementation is in embedder.py.
"""
from app.rag.embedder import embed_texts, embed_query, get_model

__all__ = ["embed_texts", "embed_query", "get_model"]
