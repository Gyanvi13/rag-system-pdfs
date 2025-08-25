from sentence_transformers import SentenceTransformer
from core.config import EMBEDDING_MODEL
from retrieval.vector import upsert_vectors
import uuid

_model = None

def get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL)
    return _model

def encode(texts):
    return get_model().encode(texts, normalize_embeddings=True).tolist()

def embed_chunks(metas):
    """
    Embed chunks and upsert to Qdrant safely.
    Ensures all IDs are UUIDs.
    """
    # Ensure all chunk_ids are valid UUIDs
    for m in metas:
        try:
            uuid.UUID(m["chunk_id"])
        except ValueError:
            new_uuid = str(uuid.uuid4())
            print(f"[INFO] Replacing invalid chunk_id {m['chunk_id']} with {new_uuid}")
            m["chunk_id"] = new_uuid

    texts = [m["text"] for m in metas]
    vecs = encode(texts)

    try:
        ids = [m["chunk_id"] for m in metas]
        upsert_vectors(ids, vecs, metas)
    except Exception as e:
        print("[ERROR] Failed to upsert vectors:", e)
        raise
