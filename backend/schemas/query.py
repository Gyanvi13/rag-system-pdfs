from pydantic import BaseModel
from typing import List, Dict, Any


class QueryRequest(BaseModel):
    question: str
    doc_ids: List[str]
    top_k: int = 5


class Citation(BaseModel):
    chunk_id: str
    doc_id: str
    pages: List[int]
    snippet: str
    bboxes: Dict[str, list]  # page_num -> list[[x0,y0,x1,y1]]


class QueryResponse(BaseModel):
    answer: str
    citations: List[Citation]