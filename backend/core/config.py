import os
from dotenv import load_dotenv

load_dotenv()

DATA_DIR = os.getenv("DATA_DIR", "data")
BLOB_DIR = os.path.join(DATA_DIR, "blobs")
META_DIR = os.path.join(DATA_DIR, "meta")
PAGES_DIR = os.path.join(DATA_DIR, "pages")
CHUNKS_META_DIR = os.path.join(META_DIR, "chunks")

QDRANT_HOST = os.getenv("QDRANT_HOST", "qdrant")
QDRANT_PORT = int(os.getenv("QDRANT_PORT", 6333))
QDRANT_COLLECTION = os.getenv("QDRANT_COLLECTION", "chunks")

EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "BAAI/bge-small-en-v1.5")
RERANKER_MODEL = os.getenv("RERANKER_MODEL", "BAAI/bge-reranker-base")

OLLAMA_BASE = os.getenv("OLLAMA_BASE", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "mistral:7b-instruct-q4_K_M")



# Ensure directories exist
for d in [BLOB_DIR, META_DIR, CHUNKS_META_DIR, PAGES_DIR]:
    os.makedirs(d, exist_ok=True)
