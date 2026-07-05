"""
Embedder — local sentence-transformers model (all-MiniLM-L6-v2).
No API key, no GPU needed, runs on CPU fine.
"""
from typing import List
import numpy as np
from sentence_transformers import SentenceTransformer

from app.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

_model: SentenceTransformer = None


def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        logger.info("embedder.loading_model", model=settings.embedding_model)
        _model = SentenceTransformer(settings.embedding_model)
        logger.info("embedder.model_loaded")
    return _model


def embed_texts(texts: List[str]) -> np.ndarray:
    """Embed a list of texts — returns (N, 384) numpy array."""
    if not texts:
        return np.array([])
    model = get_model()
    embeddings = model.encode(texts, show_progress_bar=False, normalize_embeddings=True)
    return embeddings


def embed_query(query: str) -> np.ndarray:
    """Embed a single query string."""
    return embed_texts([query])[0]
