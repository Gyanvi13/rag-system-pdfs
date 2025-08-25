import os
import uuid
from typing import Tuple
from fastapi import UploadFile
from PIL import Image
import fitz
from core.config import BLOB_DIR, PAGES_DIR, META_DIR
from core.storage import save_json
from ingestion.ocr import ocr_image_to_words
from ingestion.chunk import simple_chunks
from retrieval.embeddings import embed_chunks


async def process_pdf(doc_id: str, file: UploadFile) -> Tuple[int, dict]:
    # Save PDF
    doc_dir = os.path.join(BLOB_DIR, doc_id)
    os.makedirs(doc_dir, exist_ok=True)
    pdf_path = os.path.join(doc_dir, "doc.pdf")
    with open(pdf_path, "wb") as f:
        f.write(await file.read())

    # Save page images
    out_img_dir = os.path.join(PAGES_DIR, doc_id)
    os.makedirs(out_img_dir, exist_ok=True)

    pdf = fitz.open(pdf_path)
    lines = []
    page_count = len(pdf)

    for i, page in enumerate(pdf, start=1):
        pix = page.get_pixmap(dpi=180)
        img_path = os.path.join(out_img_dir, f"page_{i}.png")
        pix.save(img_path)

        text = page.get_text("text").strip()
        if text:
            words = page.get_text("words")
            lines.append({
                "text": text,
                "page": i,
                "bboxes_by_page": {i: [[w[0], w[1], w[2], w[3]] for w in words]},
            })
        else:
            pil_img = Image.open(img_path)
            words = ocr_image_to_words(pil_img)
            text = " ".join(w["t"] for w in words)
            lines.append({
                "text": text,
                "page": i,
                "bboxes_by_page": {i: [w["bbox"] for w in words]},
            })

    # Chunking
    chunks = simple_chunks(lines)

    # Upsert to Qdrant
    upserts = []
    vector_ids = []
    vectors = []

    for ch in chunks:
        chunk_id = str(uuid.uuid4())  # ✅ valid UUID
        meta = {
            "chunk_id": chunk_id,
            "doc_id": doc_id,
            "pages": sorted({int(p) for p in map(int, ch["bboxes"].keys())}),
            "bboxes": ch["bboxes"],
            "text": ch["text"][:2000],
        }

        save_json(os.path.join(META_DIR, "chunks", f"{chunk_id}.json"), meta)
        upserts.append(meta)

        # For testing, generate dummy vector of size 384
        vectors.append([0.0] * 384)
        vector_ids.append(chunk_id)

    # Embed real vectors here in production
    embed_chunks(upserts)  # Should return embeddings of length len(upserts)

    stats = {"chunks": len(chunks)}
    return page_count, stats
