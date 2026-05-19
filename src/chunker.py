"""
Text Chunker — splits documents into overlapping chunks.
Uses word-count as a proxy for token count (fast, no tokeniser needed).
"""

from typing import List, Dict, Any


class TextChunker:
    """Split documents into fixed-size overlapping text chunks."""

    def __init__(self, chunk_size: int = 300, chunk_overlap: int = 50):
        """
        Args:
            chunk_size:    Approximate number of words per chunk.
            chunk_overlap: Number of words to repeat between consecutive chunks.
        """
        self.chunk_size    = chunk_size
        self.chunk_overlap = chunk_overlap

    def split_documents(self, docs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Split a list of document dicts into chunks."""
        all_chunks = []
        for doc in docs:
            chunks = self._split_text(doc["text"], doc["metadata"])
            all_chunks.extend(chunks)
        print(f"[Chunker] Created {len(all_chunks)} chunks from {len(docs)} document(s).")
        return all_chunks

    def _split_text(self, text: str, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Split a single text into overlapping word-window chunks."""
        # Normalise whitespace
        words = text.split()
        if not words:
            return []

        step   = max(1, self.chunk_size - self.chunk_overlap)
        chunks = []
        idx    = 0

        while idx < len(words):
            end         = min(idx + self.chunk_size, len(words))
            chunk_words = words[idx:end]
            chunk_text  = " ".join(chunk_words)

            chunks.append({
                "text": chunk_text,
                "metadata": {
                    **metadata,
                    "chunk_index": len(chunks),
                    "word_start": idx,
                    "word_end": end,
                },
            })

            if end == len(words):
                break
            idx += step

        return chunks
