import uuid
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from schemas.ingest import IngestResponse
from ingestion.pdf_ingest import process_pdf

router = APIRouter()

@router.post("/", response_model=IngestResponse)
async def ingest(file: UploadFile = File(...)):
    # Validate file type
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    doc_id = str(uuid.uuid4())

    try:
        pages, stats = await process_pdf(doc_id, file)

        return {
            "doc_id": doc_id,
            "pages": pages,
            "stats": stats
        }

    except Exception as e:
        # Always return JSON, never plain text
        return JSONResponse(
            status_code=500,
            content={
                "status": "error",
                "message": "Failed to process PDF",
                "details": str(e)
            }
        )

    # Return successful ingestion info
    return IngestResponse(
        doc_id=doc_id,
        pages=pages,
        stats=stats
    )
