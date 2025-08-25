# 📘 Retrieval-Augmented Generation (RAG) over PDFs

This project is an end-to-end Retrieval-Augmented Generation (RAG) system that allows you to:
✅ Ingest PDFs (both native and scanned using OCR)
✅ Chunk, embed, and index content in Qdrant
✅ Ask questions and get answers with citations + evidence highlighting
✅ Run locally with open-source stack
✅ Web UI for chat over PDFs

# ⚙️ Tech Stack

Backend → FastAPI + Uvicorn

Database / Vector Store → Qdrant

Embeddings → Hugging Face (BAAI/bge-small-en-v1.5)

Reranker → Hugging Face (BAAI/bge-reranker-base)

LLM → Ollama (Mistral, LLaMA) or alternative LLMs

UI → Streamlit

# 🚀 Features

📄 PDF ingestion (native + OCR for scanned)

🔪 Smart chunking of documents

📦 Vector embeddings stored in Qdrant

🔍 Retriever + reranker for relevant passages

🤖 LLM answers with inline citations like [D1 p.3]

🌐 Simple UI for chatting with PDFs

# 🛠️ Setup
1. Clone Repo
git clone https://github.com/<your-username>/rag-system-pdfs.git
cd rag-system-pdfs

2. Environment Variables

Create a .env file in project root:

DATA_DIR=data
QDRANT_HOST=localhost
QDRANT_PORT=6333
QDRANT_COLLECTION=chunks

# Models
EMBEDDING_MODEL=BAAI/bge-small-en-v1.5
RERANKER_MODEL=BAAI/bge-reranker-base

# LLM Options
OLLAMA_BASE=http://localhost:11434
OLLAMA_MODEL=mistral:7b-instruct

# Run with Docker (Recommended)
docker compose up -d --build


# Services:

UI → http://localhost:8501

API → http://localhost:8000/docs

Qdrant → http://localhost:6333
