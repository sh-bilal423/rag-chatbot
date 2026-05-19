"""
scripts/ingest.py — CLI tool to pre-build the vector index from documents in data/documents/.

Usage:
    python scripts/ingest.py
    python scripts/ingest.py --backend chromadb --chunk-size 400

This is optional — the Streamlit UI also builds the index interactively.
"""

import sys
import argparse
from pathlib import Path

# Ensure project root is on path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.document_loader import DocumentLoader
from src.chunker import TextChunker
from src.embedder import Embedder
from src.vector_store import VectorStore
import pickle


def main():
    parser = argparse.ArgumentParser(description="Ingest documents into vector store")
    parser.add_argument("--docs-dir",    default="data/documents", help="Directory with documents")
    parser.add_argument("--backend",     default="faiss", choices=["faiss", "chromadb"])
    parser.add_argument("--chunk-size",  type=int, default=300)
    parser.add_argument("--chunk-overlap", type=int, default=50)
    parser.add_argument("--output",      default="data/vector_store.pkl", help="(FAISS only) save path")
    args = parser.parse_args()

    docs_dir = Path(args.docs_dir)
    if not docs_dir.exists():
        print(f"[Error] Documents directory not found: {docs_dir}")
        sys.exit(1)

    paths = list(docs_dir.glob("*.pdf")) + list(docs_dir.glob("*.txt")) + list(docs_dir.glob("*.md"))
    if not paths:
        print(f"[Error] No PDF/TXT/MD files found in {docs_dir}")
        sys.exit(1)

    print(f"\n📂 Found {len(paths)} document(s): {[p.name for p in paths]}")

    # 1. Load
    loader = DocumentLoader()
    docs   = loader.load_documents(paths)
    print(f"✅ Loaded {len(docs)} documents.")

    # 2. Chunk
    chunker = TextChunker(chunk_size=args.chunk_size, chunk_overlap=args.chunk_overlap)
    chunks  = chunker.split_documents(docs)
    print(f"✅ Created {len(chunks)} chunks.")

    # 3. Embed
    embedder   = Embedder()
    texts      = [c["text"] for c in chunks]
    metadatas  = [c["metadata"] for c in chunks]
    embeddings = embedder.embed_texts(texts)
    print(f"✅ Generated embeddings: {embeddings.shape}")

    # 4. Build vector store
    vs = VectorStore(backend=args.backend)
    vs.build(texts, embeddings, metadatas)

    # 5. Save (FAISS only — ChromaDB is already persisted)
    if args.backend == "faiss":
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "wb") as f:
            pickle.dump({"vector_store": vs, "texts": texts, "metadatas": metadatas}, f)
        print(f"✅ FAISS index saved to: {output_path}")
    else:
        print(f"✅ ChromaDB index persisted to: data/chroma_db/")

    print("\n🎉 Ingestion complete! Run the app with: streamlit run app.py")


if __name__ == "__main__":
    main()
