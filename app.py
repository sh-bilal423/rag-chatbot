"""
TEYZIX CORE — RAG-Based Internal Knowledge Chatbot
Main Streamlit Application
"""

import streamlit as st
import os
import time
from pathlib import Path

from src.document_loader import DocumentLoader
from src.chunker import TextChunker
from src.embedder import Embedder
from src.vector_store import VectorStore
from src.retriever import Retriever
from src.llm_client import LLMClient
from src.prompt_builder import PromptBuilder

# ─── Page Config ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="TEYZIX CORE Knowledge Bot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        padding: 1.5rem 2rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
        color: white;
    }
    .main-header h1 { margin: 0; font-size: 1.8rem; }
    .main-header p  { margin: 0.3rem 0 0; opacity: 0.75; font-size: 0.9rem; }
    .chat-user {
        background: #e8f4fd;
        border-left: 4px solid #2196F3;
        padding: 0.8rem 1rem;
        border-radius: 0 8px 8px 0;
        margin: 0.5rem 0;
    }
    .chat-assistant {
        background: #f0f9f0;
        border-left: 4px solid #4CAF50;
        padding: 0.8rem 1rem;
        border-radius: 0 8px 8px 0;
        margin: 0.5rem 0;
    }
    .status-box {
        padding: 0.6rem 1rem;
        border-radius: 8px;
        font-size: 0.85rem;
        margin: 0.3rem 0;
    }
    .status-ok   { background: #e8f5e9; color: #2e7d32; border: 1px solid #a5d6a7; }
    .status-warn { background: #fff3e0; color: #e65100; border: 1px solid #ffcc80; }
    .stButton>button {
        border-radius: 8px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# ─── Session State Init ──────────────────────────────────────────────────────
def init_session():
    defaults = {
        "chat_history": [],
        "vector_store_ready": False,
        "vector_store": None,
        "retriever": None,
        "llm_client": None,
        "embedder": None,
        "indexed_docs": [],
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_session()

# ─── Header ─────────────────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1>🤖 TEYZIX CORE Knowledge Chatbot</h1>
    <p>RAG-powered assistant — ask anything about your internal documents</p>
</div>
""", unsafe_allow_html=True)

# ─── Sidebar ────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("⚙️ Configuration")

    # LLM Provider
    st.subheader("🧠 LLM Provider")
    llm_provider = st.selectbox(
        "Choose provider",
        ["OpenRouter (Free)", "Ollama (Local)"],
        help="OpenRouter uses free cloud models. Ollama runs models locally.",
    )

    if llm_provider == "OpenRouter (Free)":
        api_key = st.text_input(
            "OpenRouter API Key",
            type="password",
            help="Get a free key at https://openrouter.ai",
        )
        model_name = st.selectbox(
            "Model",
            [
                "openrouter/free",                              # ← Auto-picks any working free model (recommended)
                "meta-llama/llama-3.3-70b-instruct:free",      # Strong general-purpose
                "meta-llama/llama-3.2-3b-instruct:free",       # Fast, lightweight
                "google/gemma-4-31b-it:free",                  # Good quality
                "nvidia/nemotron-3-nano-30b-a3b:free",         # NVIDIA free
                "nousresearch/hermes-3-llama-3.1-405b:free",   # Large, high quality
                "openai/gpt-oss-20b:free",                     # OpenAI free tier
            ],
            help="'openrouter/free' auto-routes to any available free model — best for reliability.",
        )
    else:
        api_key = ""
        model_name = st.text_input(
            "Ollama Model Name",
            value="mistral",
            help="Run: ollama pull mistral",
        )
        ollama_url = st.text_input(
            "Ollama Base URL",
            value="http://localhost:11434",
        )

    # Vector Store
    st.subheader("🗄️ Vector Store")
    vs_backend = st.selectbox("Backend", ["FAISS", "ChromaDB"])

    # Retrieval settings
    st.subheader("🔍 Retrieval")
    top_k = st.slider("Top-K chunks", 1, 10, 3)
    chunk_size   = st.slider("Chunk size (tokens)", 100, 800, 300)
    chunk_overlap = st.slider("Chunk overlap (tokens)", 0, 200, 50)

    st.divider()

    # Document Upload
    st.subheader("📂 Upload Documents")
    uploaded_files = st.file_uploader(
        "Upload PDF / TXT / MD files",
        type=["pdf", "txt", "md"],
        accept_multiple_files=True,
    )

    col1, col2 = st.columns(2)
    with col1:
        build_btn = st.button("🔨 Build Index", use_container_width=True)
    with col2:
        clear_btn = st.button("🗑️ Clear Index", use_container_width=True)

    # Status
    st.divider()
    st.subheader("📊 Status")
    if st.session_state.vector_store_ready:
        n = len(st.session_state.indexed_docs)
        st.markdown(f'<div class="status-box status-ok">✅ Index ready — {n} document(s)</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="status-box status-warn">⚠️ No index — upload & build</div>', unsafe_allow_html=True)

    if st.button("🗒️ Clear Chat History", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()

# ─── Build / Clear Index Logic ───────────────────────────────────────────────
if clear_btn:
    st.session_state.vector_store_ready = False
    st.session_state.vector_store = None
    st.session_state.retriever = None
    st.session_state.indexed_docs = []
    st.sidebar.success("Index cleared.")

if build_btn:
    if not uploaded_files:
        st.sidebar.error("Please upload at least one document.")
    else:
        with st.spinner("🔄 Processing documents and building index…"):
            # Save uploads to temp dir
            tmp_dir = Path("data/documents")
            tmp_dir.mkdir(parents=True, exist_ok=True)

            saved_paths = []
            for f in uploaded_files:
                dest = tmp_dir / f.name
                dest.write_bytes(f.read())
                saved_paths.append(dest)

            try:
                # 1. Load documents
                loader  = DocumentLoader()
                docs    = loader.load_documents(saved_paths)

                # 2. Chunk text
                chunker = TextChunker(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
                chunks  = chunker.split_documents(docs)

                # 3. Embed
                embedder = Embedder()
                st.session_state.embedder = embedder
                texts      = [c["text"] for c in chunks]
                metadatas  = [c["metadata"] for c in chunks]
                embeddings = embedder.embed_texts(texts)

                # 4. Build vector store
                vs = VectorStore(backend=vs_backend.lower())
                vs.build(texts, embeddings, metadatas)
                st.session_state.vector_store = vs

                # 5. Retriever
                st.session_state.retriever = Retriever(vs, embedder, top_k=top_k)
                st.session_state.vector_store_ready = True
                st.session_state.indexed_docs = [f.name for f in uploaded_files]

                st.sidebar.success(f"✅ Index built from {len(chunks)} chunks!")
            except Exception as e:
                st.sidebar.error(f"Error building index: {e}")

# ─── LLM Client (lazy init) ──────────────────────────────────────────────────
def get_llm():
    provider = "openrouter" if llm_provider.startswith("OpenRouter") else "ollama"
    kwargs = {"model": model_name, "provider": provider}
    if provider == "openrouter":
        kwargs["api_key"] = api_key
    else:
        kwargs["base_url"] = ollama_url if "ollama_url" in dir() else "http://localhost:11434"
    return LLMClient(**kwargs)

# ─── Chat Interface ──────────────────────────────────────────────────────────
st.subheader("💬 Chat")

# Render history
for msg in st.session_state.chat_history:
    if msg["role"] == "user":
        st.markdown(f'<div class="chat-user">👤 <strong>You:</strong><br>{msg["content"]}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="chat-assistant">🤖 <strong>Assistant:</strong><br>{msg["content"]}</div>', unsafe_allow_html=True)

# Input
with st.form("chat_form", clear_on_submit=True):
    col_q, col_btn = st.columns([5, 1])
    with col_q:
        user_query = st.text_input("Ask a question about your documents…", label_visibility="collapsed")
    with col_btn:
        submit = st.form_submit_button("Send ➤", use_container_width=True)

if submit and user_query.strip():
    if not st.session_state.vector_store_ready:
        st.warning("⚠️ Please upload documents and build the index first.")
    elif llm_provider.startswith("OpenRouter") and not api_key:
        st.warning("⚠️ Please enter your OpenRouter API key in the sidebar.")
    else:
        st.session_state.chat_history.append({"role": "user", "content": user_query})

        with st.spinner("🔍 Retrieving context and generating answer…"):
            try:
                # Retrieve
                retriever = st.session_state.retriever
                context_chunks = retriever.retrieve(user_query)

                # Build prompt
                builder = PromptBuilder()
                prompt  = builder.build(user_query, context_chunks, st.session_state.chat_history[:-1])

                # Generate
                llm = get_llm()
                answer = llm.generate(prompt)

                st.session_state.chat_history.append({"role": "assistant", "content": answer})

                # Show sources
                sources = list({c["metadata"].get("source", "Unknown") for c in context_chunks})
                if sources:
                    with st.expander("📎 Sources used"):
                        for s in sources:
                            st.write(f"• {s}")
            except Exception as e:
                err = f"Error generating response: {e}"
                st.session_state.chat_history.append({"role": "assistant", "content": err})

        st.rerun()
