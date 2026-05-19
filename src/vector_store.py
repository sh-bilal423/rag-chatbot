"""
Vector Store — supports FAISS (default) and ChromaDB backends.
"""

from typing import List, Dict, Any, Tuple
import numpy as np
import os


class VectorStore:
    """
    Unified vector store abstraction.
    backend='faiss'   — uses FAISS (recommended, fastest on CPU)
    backend='chromadb' — uses ChromaDB (persistent, good for large corpora)
    """

    def __init__(self, backend: str = "faiss", persist_dir: str = "data/chroma_db"):
        self.backend     = backend.lower()
        self.persist_dir = persist_dir
        self._index      = None   # FAISS index
        self._texts      = []     # parallel list to FAISS index
        self._metadatas  = []
        self._collection = None   # ChromaDB collection

    # ──────────────────────────────────────────────────────────────────────────
    # Public API
    # ──────────────────────────────────────────────────────────────────────────

    def build(
        self,
        texts: List[str],
        embeddings: np.ndarray,
        metadatas: List[Dict[str, Any]],
    ) -> None:
        """Build (or rebuild) the index from scratch."""
        if self.backend == "faiss":
            self._build_faiss(texts, embeddings, metadatas)
        else:
            self._build_chroma(texts, embeddings, metadatas)

    def search(
        self, query_embedding: np.ndarray, top_k: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Return top_k results as list of dicts:
        [{"text": ..., "metadata": ..., "score": ...}, ...]
        """
        if self.backend == "faiss":
            return self._search_faiss(query_embedding, top_k)
        else:
            return self._search_chroma(query_embedding, top_k)

    # ──────────────────────────────────────────────────────────────────────────
    # FAISS
    # ──────────────────────────────────────────────────────────────────────────

    def _build_faiss(self, texts, embeddings, metadatas):
        import faiss
        dim = embeddings.shape[1]
        # Inner-product index (works as cosine when embeddings are normalised)
        self._index     = faiss.IndexFlatIP(dim)
        self._index.add(embeddings)
        self._texts     = list(texts)
        self._metadatas = list(metadatas)
        print(f"[FAISS] Index built with {self._index.ntotal} vectors (dim={dim})")

    def _search_faiss(self, query_vec, top_k):
        import faiss
        q = np.array([query_vec], dtype=np.float32)
        scores, indices = self._index.search(q, min(top_k, self._index.ntotal))
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0:
                continue
            results.append({
                "text":     self._texts[idx],
                "metadata": self._metadatas[idx],
                "score":    float(score),
            })
        return results

    # ──────────────────────────────────────────────────────────────────────────
    # ChromaDB
    # ──────────────────────────────────────────────────────────────────────────

    def _build_chroma(self, texts, embeddings, metadatas):
        import chromadb
        os.makedirs(self.persist_dir, exist_ok=True)
        client = chromadb.PersistentClient(path=self.persist_dir)

        # Drop and recreate collection for fresh build
        try:
            client.delete_collection("teyzix_kb")
        except Exception:
            pass

        self._collection = client.create_collection(
            name="teyzix_kb",
            metadata={"hnsw:space": "cosine"},
        )

        ids = [f"chunk_{i}" for i in range(len(texts))]
        # ChromaDB expects list of lists
        emb_list = embeddings.tolist()

        self._collection.add(
            ids=ids,
            embeddings=emb_list,
            documents=texts,
            metadatas=metadatas,
        )
        print(f"[ChromaDB] Collection built with {len(texts)} documents.")

    def _search_chroma(self, query_vec, top_k):
        results = self._collection.query(
            query_embeddings=[query_vec.tolist()],
            n_results=top_k,
            include=["documents", "metadatas", "distances"],
        )
        output = []
        for doc, meta, dist in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0],
        ):
            output.append({
                "text":     doc,
                "metadata": meta,
                "score":    1.0 - dist,   # convert distance to similarity
            })
        return output
