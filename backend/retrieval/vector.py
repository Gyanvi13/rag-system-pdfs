import uuid
from qdrant_client import QdrantClient
from qdrant_client.http import models
from core.config import QDRANT_HOST, QDRANT_PORT, QDRANT_COLLECTION

_client = QdrantClient(QDRANT_HOST, port=QDRANT_PORT)


def ensure_collection():
    collections = _client.get_collections().collections
    names = {c.name for c in collections}
    if QDRANT_COLLECTION not in names:
        _client.recreate_collection(
            collection_name=QDRANT_COLLECTION,
            vectors_config=models.VectorParams(size=384, distance=models.Distance.COSINE),
        )


def upsert_vectors(ids, vectors, payloads):
    if not (len(ids) == len(vectors) == len(payloads)):
        raise ValueError(
            f"Length mismatch: ids={len(ids)}, vectors={len(vectors)}, payloads={len(payloads)}"
        )

    # Ensure all IDs are valid UUIDs
    safe_ids = []
    for i, _id in enumerate(ids):
        try:
            uuid_obj = uuid.UUID(str(_id))
            safe_ids.append(str(uuid_obj))
        except ValueError:
            # Generate a new UUID if invalid
            new_uuid = str(uuid.uuid4())
            print(f"[INFO] Replacing invalid ID {_id} with new UUID {new_uuid}")
            safe_ids.append(new_uuid)

    _client.upsert(
        collection_name=QDRANT_COLLECTION,
        points=models.Batch(ids=safe_ids, vectors=vectors, payloads=payloads),
    )


def search(query_vec, doc_ids=None, top_k=8):
    filt = None
    if doc_ids:
        filt = models.Filter(
            must=[models.FieldCondition(key="doc_id", match=models.MatchAny(any=doc_ids))]
        )
    return _client.search(
        collection_name=QDRANT_COLLECTION,
        query_vector=query_vec,
        limit=top_k,
        query_filter=filt,
    )
