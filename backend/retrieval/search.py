from sentence_transformers import CrossEncoder
from schemas.query import QueryRequest, QueryResponse, Citation
from retrieval.embeddings import encode
from retrieval.vector import search as vect_search
from retrieval.hybrid import bm25_topk, rrf_fuse

from llm.ollama_client import generate_answer

_reranker = None

def get_reranker():
    global _reranker
    if _reranker is None:
        _reranker = CrossEncoder('BAAI/bge-reranker-base', max_length=512)
    return _reranker

async def answer_question(req: QueryRequest) -> QueryResponse:
    q_vec = encode([req.question])[0]
    v_hits = vect_search(q_vec, doc_ids=req.doc_ids, top_k=max(12, req.top_k))
    b_hits = bm25_topk(req.question, req.doc_ids, k=max(12, req.top_k))
    fused = rrf_fuse(v_hits, b_hits, top_k=max(12, req.top_k))
    pairs = [(req.question, p['text']) for _, p in fused]
    scores = get_reranker().predict(pairs).tolist() if pairs else []
    reranked = sorted(zip(fused, scores), key=lambda x: x[1], reverse=True)[:req.top_k]
    contexts = []
    citations = []
    # Limit to top 2 chunks for context
    for (cid, p), _s in reranked[:2]:
        contexts.append(p["text"])
        citations.append(Citation(
            chunk_id=p["chunk_id"],
            doc_id=p["doc_id"],
            pages=p.get("pages", []),
            snippet=p["text"][:300],
            bboxes=p.get("bboxes", {}),
        ))
    # Debug: print context sent to Ollama
    import logging
    logging.warning(f"Ollama context: {contexts}")
    answer = generate_answer(req.question, contexts, citations)
    # Fallback: if answer is empty, try with only top 1 chunk
    if not answer and reranked:
        logging.warning("Ollama returned empty answer with top 2 chunks, retrying with top 1 chunk.")
        top1 = reranked[0][0][1]
        contexts = [top1["text"]]
        citations = [Citation(
            chunk_id=top1["chunk_id"],
            doc_id=top1["doc_id"],
            pages=top1.get("pages", []),
            snippet=top1["text"][:300],
            bboxes=top1.get("bboxes", {}),
        )]
        logging.warning(f"Ollama fallback context: {contexts}")
        answer = generate_answer(req.question, contexts, citations)
    # Final fallback: if answer is still empty, return error message
    if not answer:
        logging.error("Ollama returned empty answer for all context strategies. Returning error message.")
        answer = "[Error] No response from LLM. Please check model status, logs, or try a smaller model/context."
    return QueryResponse(answer=answer, citations=citations)