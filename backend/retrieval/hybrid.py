import os
import json
import re
from typing import List, Dict, Tuple
from rank_bm25 import BM25Okapi
from core.config import META_DIR

# Simple tokenizer without backslash escapes
_word = re.compile("[A-Za-z0-9_']+")

def _tokenize(t: str) -> List[str]:
    return [w.lower() for w in _word.findall(t or "")]

def load_corpus(doc_ids: List[str]) -> Tuple[List[str], List[str], List[Dict]]:
    """
    Returns (chunk_ids, texts, payloads) for chunks belonging to selected doc_ids.
    Scans META_DIR/chunks/*.json (minimal implementation).
    """
    chunks_dir = os.path.join(META_DIR, "chunks")
    os.makedirs(chunks_dir, exist_ok=True)
    ids, texts, payloads = [], [], []
    allow = set(doc_ids) if doc_ids else None
    for name in os.listdir(chunks_dir):
        if not name.endswith('.json'):
            continue
        path = os.path.join(chunks_dir, name)
        with open(path, 'r', encoding='utf-8') as f:
            meta = json.load(f)
        if allow and meta.get('doc_id') not in allow:
            continue
        ids.append(meta['chunk_id'])
        texts.append(meta.get('text', ''))
        payloads.append(meta)
    return ids, texts, payloads

def bm25_topk(question: str, doc_ids: List[str], k: int = 12):
    chunk_ids, texts, payloads = load_corpus(doc_ids)
    if not texts:
        return []
    tokenized_corpus = [_tokenize(t) for t in texts]
    bm25 = BM25Okapi(tokenized_corpus)
    scores = bm25.get_scores(_tokenize(question))
    ranked = sorted(zip(chunk_ids, texts, payloads, scores), key=lambda x: x[3], reverse=True)
    return ranked[:k]

def rrf_fuse(vector_hits, bm25_hits, k: int = 60, top_k: int = 12):
    """
    Reciprocal Rank Fusion.
    vector_hits: qdrant hits; bm25_hits: tuples from bm25_topk
    """
    scores = {}
    payloads = {}
    for rank, h in enumerate(vector_hits, start=1):
        cid = h.payload['chunk_id']
        payloads[cid] = h.payload
        scores[cid] = scores.get(cid, 0.0) + 1.0 / (k + rank)
    for rank, h in enumerate(bm25_hits, start=1):
        cid = h[0]
        payloads[cid] = h[2]
        scores[cid] = scores.get(cid, 0.0) + 1.0 / (k + rank)
    fused = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return [(cid, payloads[cid]) for cid, _ in fused[:top_k]]