from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

# Local routers
from api.routes_ingest import router as ingest_router
from api.routes_query import router as query_router

# Core utils/config
from core.logging import setup_logging
from core.config import DATA_DIR

setup_logging()

app = FastAPI(title="RAG Local API", version="0.1.0")
app.include_router(ingest_router, prefix="/ingest", tags=["ingest"])
app.include_router(query_router, prefix="/query", tags=["query"])

# Serve data dir (e.g., /data/pages/<doc_id>/page_N.png)
app.mount("/data", StaticFiles(directory=DATA_DIR), name="data")

@app.get("/")
def health():
    return {"ok": True}

# ---------------- Global Exception Handler ----------------
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Catch all unhandled exceptions and return a JSON response.
    This ensures the frontend never crashes due to non-JSON responses.
    """
    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "message": "Internal server error",
            "details": str(exc),
        },
    )
