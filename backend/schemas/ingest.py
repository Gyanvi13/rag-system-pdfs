from pydantic import BaseModel


class IngestResponse(BaseModel):
    doc_id: str
    pages: int
    stats: dict