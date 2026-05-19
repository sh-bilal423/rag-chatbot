# 🤖 TEYZIX CORE — RAG-Based Internal Knowledge Chatbot

**Task:** AI-2 | **Domain:** Artificial Intelligence | **Level:** Beginner  
**Deadline:** 20th May 2026 | **Type:** Individual

---

## 📋 Table of Contents

1. [What This Project Does](#what-this-project-does)  
2. [System Requirements](#system-requirements)  
3. [Technology Stack](#technology-stack)  
4. [Project Structure](#project-structure)  
5. [Setup Guide (Step by Step)](#setup-guide)  
6. [Choosing Your LLM: OpenRouter vs Ollama](#choosing-your-llm)  
7. [Running the App](#running-the-app)  
8. [How to Use the Chatbot](#how-to-use-the-chatbot)  
9. [How RAG Works (Simple Explanation)](#how-rag-works)  
10. [Troubleshooting](#troubleshooting)  

---

## What This Project Does

This chatbot lets employees ask questions about internal company documents (HR policies, onboarding manuals, technical wikis, etc.) and get accurate, document-based answers powered by AI.

**Example questions you can ask:**
- *"How many annual leave days do I get?"*
- *"What is the remote work policy?"*
- *"How do I request overtime?"*
- *"What is the probation period for new employees?"*

The AI **only answers from your uploaded documents** — it never makes things up.

---

## System Requirements

| Requirement | Minimum |
|-------------|---------|
| RAM | 8 GB |
| Storage | 10 GB free (256 GB SSD recommended) |
| OS | Windows 10/11, macOS 12+, or Ubuntu 20.04+ |
| Python | 3.10 or higher |
| Internet | Required for OpenRouter; optional for Ollama |

> ⚠️ **8 GB RAM Note:** The default model (`all-MiniLM-L6-v2`) uses ~200 MB RAM. The LLM (if using Ollama) needs 4–8 GB depending on the model. OpenRouter offloads the LLM to the cloud, so it needs minimal RAM.

---

## Technology Stack

| Component | Technology | Why |
|-----------|-----------|-----|
| **UI** | Streamlit | Fast Python web apps, no frontend knowledge needed |
| **Embeddings** | SentenceTransformers (`all-MiniLM-L6-v2`) | Small (22 MB), fast, runs on CPU |
| **Vector Store** | FAISS (default) or ChromaDB | Fast similarity search |
| **LLM** | OpenRouter free-tier OR Ollama local | No paid APIs required |
| **PDF Reading** | pdfplumber | Best text extraction from PDFs |
| **Language** | Python 3.10+ | As required |

---

## Project Structure

```
rag_chatbot/
│
├── app.py                   ← Main Streamlit app (run this)
│
├── src/
│   ├── document_loader.py   ← Load PDF, TXT, MD files
│   ├── chunker.py           ← Split text into overlapping chunks
│   ├── embedder.py          ← Convert text to vectors (SentenceTransformers)
│   ├── vector_store.py      ← FAISS / ChromaDB index
│   ├── retriever.py         ← Find relevant chunks for a query
│   ├── prompt_builder.py    ← Combine query + context into a prompt
│   └── llm_client.py        ← Call OpenRouter or Ollama API
│
├── scripts/
│   └── ingest.py            ← Optional CLI to pre-build the index
│
├── data/
│   └── documents/           ← Put your documents here
│       ├── hr_policy.md     ← Sample HR document (included)
│       └── technical_wiki.md← Sample tech wiki (included)
│
├── requirements.txt         ← Python dependencies
├── .env.example             ← Template for API keys
└── README.md                ← This file
```

---

## Setup Guide

Follow these steps **in order**. Do not skip any step.

---

### Step 1 — Install Python 3.10+

**Check if you already have it:**
```bash
python --version
# Should print Python 3.10.x or higher
```

**If not installed:**
- **Windows:** Download from https://www.python.org/downloads/ — check ✅ "Add Python to PATH" during installation
- **macOS:** `brew install python@3.11` (requires Homebrew)
- **Ubuntu/Debian:** `sudo apt update && sudo apt install python3.11 python3.11-venv`

---

### Step 2 — Download This Project

**Option A — Download ZIP (easiest):**
1. Download the project ZIP
2. Extract it to a folder, e.g. `C:\Projects\rag_chatbot` or `~/Projects/rag_chatbot`

**Option B — Clone with Git:**
```bash
git clone <your-repo-url>
cd rag_chatbot
```

---

### Step 3 — Create a Virtual Environment

A virtual environment keeps this project's dependencies isolated from your system Python.

```bash
# Navigate to the project folder first
cd rag_chatbot

# Create virtual environment
python -m venv venv

# Activate it:

# Windows (Command Prompt):
venv\Scripts\activate

# Windows (PowerShell):
venv\Scripts\Activate.ps1

# macOS / Linux:
source venv/bin/activate
```

> ✅ You'll know it's active when you see `(venv)` at the start of your terminal prompt.

---

### Step 4 — Install Dependencies

With the virtual environment **activated**, run:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

> ⏱️ This will take **5–15 minutes** the first time. It downloads:
> - PyTorch (~700 MB) — the deep learning framework
> - SentenceTransformers (~50 MB) — the embedding library
> - FAISS, Streamlit, and other packages

**If you get errors:**

```bash
# If PyTorch is slow to install, use the CPU-only version (smaller):
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
```

---

### Step 5 — Choose Your LLM Provider

You need a **language model** to generate answers. Choose one:

---

#### Option A: OpenRouter (Recommended for Beginners)

OpenRouter gives you access to free AI models through the cloud. No GPU needed.

1. Go to **https://openrouter.ai**
2. Click **Sign Up** (free)
3. Go to **API Keys** → **Create Key**
4. Copy your key (starts with `sk-or-...`)
5. You're done — enter the key in the Streamlit sidebar when you run the app

**Free models available:**
- `mistralai/mistral-7b-instruct:free` ← Best quality free option
- `meta-llama/llama-3-8b-instruct:free`
- `google/gemma-7b-it:free`

> 💡 Free tier limits: ~20 requests/minute. Plenty for personal/demo use.

---

#### Option B: Ollama (Runs 100% Locally — No Internet Needed)

Ollama runs AI models on your own computer. No API key needed, but uses more RAM.

**Step 5a — Install Ollama:**
- **Windows:** Download from https://ollama.com/download/windows
- **macOS:** `brew install ollama` OR download from https://ollama.com/download/mac
- **Linux:** `curl -fsSL https://ollama.com/install.sh | sh`

**Step 5b — Download a model:**

Open a **new terminal** (keep your venv terminal open) and run:

```bash
# Mistral 7B — best for 8 GB RAM (4.1 GB download)
ollama pull mistral

# OR a smaller model for very limited RAM:
ollama pull phi3        # 2.3 GB — good quality, less RAM
ollama pull tinyllama   # 638 MB — minimal RAM, lower quality
```

**Step 5c — Start Ollama server:**
```bash
ollama serve
```

> Keep this terminal open while using the chatbot. Ollama must be running.

**RAM requirements by model:**

| Model | Download Size | RAM Needed |
|-------|--------------|------------|
| `mistral` | 4.1 GB | ~5 GB |
| `phi3` | 2.3 GB | ~3 GB |
| `tinyllama` | 638 MB | ~1 GB |

> ⚠️ With 8 GB RAM total, use `phi3` or `tinyllama` with Ollama to leave room for other processes. Or just use OpenRouter which needs ~0 extra RAM.

---

### Step 6 — Configure API Key (OpenRouter only)

Copy the example environment file:

```bash
# Windows:
copy .env.example .env

# macOS / Linux:
cp .env.example .env
```

Open `.env` in any text editor and add your key:

```
OPENROUTER_API_KEY=sk-or-your-actual-key-here
```

> You can also just paste it directly in the Streamlit sidebar — no `.env` file needed.

---

### Step 7 — Run the Application

Make sure your virtual environment is active, then:

```bash
streamlit run app.py
```

Your browser will automatically open at **http://localhost:8501**

> If your browser doesn't open automatically, navigate to http://localhost:8501 manually.

---

## Choosing Your LLM

| | OpenRouter | Ollama |
|--|-----------|--------|
| **Setup time** | 2 minutes | 10–30 minutes |
| **Internet required** | Yes | No (after download) |
| **RAM usage** | Low (~200 MB for embeddings only) | High (3–5 GB for model) |
| **Speed** | Depends on internet | Fast on good hardware |
| **Privacy** | Data sent to cloud | 100% local |
| **API Key** | Required (free) | Not required |
| **Best for** | Getting started quickly | Offline/private use |

---

## Running the App

```bash
# 1. Activate virtual environment
source venv/bin/activate          # macOS/Linux
venv\Scripts\activate             # Windows

# 2. (If using Ollama) Start Ollama in a separate terminal:
ollama serve

# 3. Run the chatbot
streamlit run app.py
```

The app opens at **http://localhost:8501**

**To stop the app:** Press `Ctrl+C` in the terminal.

---

## How to Use the Chatbot

1. **Configure** the sidebar:
   - Choose your LLM provider (OpenRouter or Ollama)
   - Enter your API key (OpenRouter only)
   - Select a model
   - Choose vector store backend (FAISS recommended)

2. **Upload documents:**
   - Click "Upload Documents" in the sidebar
   - Select your PDF, TXT, or MD files
   - The sample documents in `data/documents/` are already provided for testing

3. **Build the index:**
   - Click **🔨 Build Index**
   - Wait for processing to complete (30–60 seconds)
   - Status will show ✅ Index ready

4. **Start chatting:**
   - Type your question in the chat box
   - Press **Send ➤**
   - The bot will retrieve relevant document sections and generate an answer
   - Source documents are shown below each answer

---

## How RAG Works

RAG (Retrieval-Augmented Generation) is a two-step process:

```
Your Question
     │
     ▼
┌─────────────────────────────────────┐
│  1. RETRIEVAL                       │
│  Your question is converted to a    │
│  vector (a list of numbers) using   │
│  SentenceTransformers.              │
│                                     │
│  The vector is compared against     │
│  all document chunks in FAISS.      │
│                                     │
│  The 3 most similar chunks are      │
│  retrieved.                         │
└─────────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────────┐
│  2. GENERATION                      │
│  The retrieved chunks + your        │
│  question are sent to the LLM       │
│  (OpenRouter or Ollama).            │
│                                     │
│  The LLM reads the context and      │
│  generates a natural language       │
│  answer based ONLY on the docs.     │
└─────────────────────────────────────┘
     │
     ▼
   Answer
```

**Why is this better than just asking ChatGPT?**
- ChatGPT doesn't know your internal documents
- ChatGPT might make up information (hallucinate)
- RAG answers are grounded in your actual documents
- You control what information the AI can use

---

## Troubleshooting

### ❌ `ModuleNotFoundError: No module named 'sentence_transformers'`
```bash
# Make sure your venv is activated, then reinstall:
pip install sentence-transformers
```

### ❌ `Error: No module named 'faiss'`
```bash
pip install faiss-cpu
```

### ❌ `ConnectionError` when using Ollama
```bash
# Make sure Ollama is running in a separate terminal:
ollama serve

# Test if it's working:
curl http://localhost:11434/api/tags
```

### ❌ OpenRouter returns 401 Unauthorized
- Check your API key is correct (starts with `sk-or-`)
- Make sure the key is pasted without extra spaces
- Try regenerating a new key at https://openrouter.ai

### ❌ App is very slow
- This is normal the first time — SentenceTransformers downloads the model (~22 MB)
- Subsequent runs use the cached model and are much faster
- Use OpenRouter instead of a large Ollama model if RAM is limited

### ❌ `streamlit: command not found`
```bash
# Make sure venv is activated:
source venv/bin/activate   # macOS/Linux
venv\Scripts\activate      # Windows

# Then try again:
streamlit run app.py
```

### ❌ Out of memory error with Ollama
Switch to a smaller model:
```bash
ollama pull phi3        # smaller, still good
ollama pull tinyllama   # very small
```
Then in the sidebar, change the model name to `phi3` or `tinyllama`.

### ❌ PDF text extraction fails
```bash
pip install pdfplumber
```
If the PDF is scanned (image-based), text extraction won't work — use text or markdown files instead.

---

## Quick Command Reference

```bash
# First-time setup
python -m venv venv
source venv/bin/activate        # or venv\Scripts\activate on Windows
pip install -r requirements.txt

# Daily use
source venv/bin/activate
ollama serve &                  # only if using Ollama
streamlit run app.py

# Pre-build index from CLI (optional)
python scripts/ingest.py
python scripts/ingest.py --backend chromadb --chunk-size 400
```

---

## Submission Checklist

- [x] Document ingestion pipeline (PDF, TXT, MD)
- [x] Text chunking with configurable size and overlap
- [x] Vector embeddings via SentenceTransformers (`all-MiniLM-L6-v2`)
- [x] FAISS vector store (default) + ChromaDB option
- [x] Retrieval system with top-K configurable chunks
- [x] Prompt assembly (query + context + history)
- [x] LLM via OpenRouter (free-tier) + Ollama (local) option
- [x] Streamlit UI with chat interface
- [x] Chat history support
- [x] Source attribution per answer
- [x] Clean modular architecture (`src/` package)
- [x] No paid APIs required
- [x] Python 3.10+ compatible
- [x] Sample documents included for testing

---

*TEYZIX CORE Internal Knowledge Chatbot — AI-2 | Built with ❤️ using Python, SentenceTransformers, FAISS, and Streamlit*
