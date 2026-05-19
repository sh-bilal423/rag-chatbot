"""
Embedder — generates dense vector embeddings using SentenceTransformers.
Uses a small, fast model suitable for 8 GB RAM machines.
"""

from typing import List
import numpy as np


class Embedder:
    """
    Wraps SentenceTransformers to embed text into dense vectors.
    Default model: all-MiniLM-L6-v2  (~22 MB, fast, good quality)
    """

    # Lightweight model — runs well on CPU with 8 GB RAM
    DEFAULT_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

    def __init__(self, model_name: str = DEFAULT_MODEL):
        print(f"[Embedder] Loading model: {model_name} …")
        from sentence_transformers import SentenceTransformer
        self.model      = SentenceTransformer(model_name)
        self.model_name = model_name
        self.dim        = self.model.get_sentence_embedding_dimension()
        print(f"[Embedder] Model ready. Embedding dim = {self.dim}")

    def embed_texts(self, texts: List[str]) -> np.ndarray:
        """
        Embed a list of strings.
        Returns np.ndarray of shape (N, dim), dtype float32.
        """
        if not texts:
            return np.empty((0, self.dim), dtype=np.float32)
        embeddings = self.model.encode(
            texts,
            batch_size=32,
            show_progress_bar=len(texts) > 50,
            convert_to_numpy=True,
            normalize_embeddings=True,   # cosine similarity via dot product
        )
        return embeddings.astype(np.float32)

    def embed_query(self, query: str) -> np.ndarray:
        """Embed a single query string. Returns shape (dim,)."""
        return self.embed_texts([query])[0]
