"""
Retriever — encodes a query and fetches relevant chunks from the vector store.
"""

from typing import List, Dict, Any

from src.embedder import Embedder
from src.vector_store import VectorStore


class Retriever:
    """Retrieve the most relevant text chunks for a given query."""

    def __init__(self, vector_store: VectorStore, embedder: Embedder, top_k: int = 3):
        self.vector_store = vector_store
        self.embedder     = embedder
        self.top_k        = top_k

    def retrieve(self, query: str) -> List[Dict[str, Any]]:
        """
        Embed the query and return top_k relevant chunks.

        Returns:
            List of dicts with keys: text, metadata, score
        """
        query_vec = self.embedder.embed_query(query)
        results   = self.vector_store.search(query_vec, top_k=self.top_k)
        print(f"[Retriever] Query: '{query[:60]}…' → {len(results)} chunks retrieved.")
        return results
