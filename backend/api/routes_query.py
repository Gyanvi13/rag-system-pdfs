from fastapi import APIRouter
from schemas.query import QueryRequest, QueryResponse
from retrieval.search import answer_question

router = APIRouter()

@router.post("/", response_model=QueryResponse)
async def query(req: QueryRequest):
    return await answer_question(req)


@router.get("/page/{doc_id}/{page}")
async def get_page_image(doc_id: str, page: int):
    from core.config import PAGES_DIR   # ✅ fixed
    import os
    path = os.path.join(PAGES_DIR, doc_id, f"page_{page}.png")
    return {"exists": os.path.exists(path), "path": f"/data/pages/{doc_id}/page_{page}.png"}


@router.get("/boxes/{chunk_id}")
async def get_boxes(chunk_id: str):
    from core.storage import load_json   # ✅ fixed
    from core.config import META_DIR     # ✅ fixed
    import os
    meta = load_json(os.path.join(META_DIR, "chunks", f"{chunk_id}.json"), default={})
    return {"bboxes": meta.get("bboxes", {}), "pages": meta.get("pages", [])}
