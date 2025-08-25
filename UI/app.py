import os
import requests
import streamlit as st
from io import BytesIO
from PIL import Image, ImageDraw

if "answer" in st.session_state and st.session_state["answer"] is None:
    del st.session_state["answer"]

import os
import requests
import streamlit as st
from io import BytesIO
from PIL import Image, ImageDraw
API_BASE = os.getenv("API_BASE", "http://api:8000")

st.set_page_config(layout="wide")
st.title("📄 Chat over PDFs (Local)")

left, right = st.columns([1, 2])

# ---------- Safe JSON wrapper ----------
def safe_json(resp):
    try:
        if resp.headers.get("content-type", "").startswith("application/json"):
            return resp.json()
        else:
            return {
                "error": f"Non-JSON response",
                "status": resp.status_code,
                "raw": resp.text,
            }
    except Exception as e:
        return {"error": f"Failed to parse JSON: {e}", "raw": resp.text}


def draw_boxes(img: Image.Image, bboxes: list, alpha=90):
    if not bboxes:
        return img
    overlay = Image.new("RGBA", img.size, (255, 255, 255, 0))
    d = ImageDraw.Draw(overlay)
    for (x0, y0, x1, y1) in bboxes:
        d.rectangle(
            [x0, y0, x1, y1],
            fill=(255, 255, 0, alpha),
            outline=(0, 0, 0, 160),
            width=2,
        )
    out = Image.alpha_composite(img.convert("RGBA"), overlay)
    return out.convert("RGB")


with left:
    st.subheader("Upload PDF")
    up = st.file_uploader("Choose a PDF", type=["pdf"])
    if up and st.button("Ingest"):
        resp = requests.post(
            f"{API_BASE}/ingest/",
            files={"file": (up.name, up.getbuffer(), up.type)},
        )
        data = safe_json(resp)

        if "doc_id" in data:
            st.session_state["doc_id"] = data["doc_id"]
            st.success(
                f"Ingested: {data['doc_id']} ({data['pages']} pages, {data['stats']['chunks']} chunks)"
            )
        else:
            st.error(f"Ingestion failed: {data}", icon="❌")

    docs = st.text_input("Doc IDs (comma-separated)", value=st.session_state.get("doc_id", ""))
    question = st.text_area("Your question")
    if st.button("Ask"):
        ids = [d.strip() for d in docs.split(",") if d.strip()]
        resp = requests.post(
            f"{API_BASE}/query/",
            json={"question": question, "doc_ids": ids, "top_k": 5},
        )
        answer = safe_json(resp)
        st.session_state["answer"] = answer


with right:
    try:
        ans = st.session_state.get("answer")
        if ans:
            if "error" in ans:
                st.error(f"Backend error: {ans['error']}", icon="❌")
                if "raw" in ans:
                    st.code(ans["raw"])
            elif not ans.get("answer"):
                st.warning("No answer returned. The backend did not generate a response.", icon="⚠️")
            else:
                st.subheader("Answer")
                st.write(ans["answer"])
                st.subheader("Citations (click to preview)")
                for i, c in enumerate(ans.get("citations", []), start=1):
                    with st.expander(f"[{i}] doc={c['doc_id']} pages={c['pages']}"):
                        st.markdown(f"**Snippet**: {c['snippet']}")
                        for pg in c.get("pages", [])[:2]:
                            try:
                                meta_resp = requests.get(f"{API_BASE}/query/page/{c['doc_id']}/{pg}")
                                meta = safe_json(meta_resp)
                                if meta.get("exists"):
                                    url = f"{API_BASE}{meta['path']}"
                                    img_bytes = requests.get(url).content
                                    img = Image.open(BytesIO(img_bytes)).convert("RGB")

                                    boxes_resp = requests.get(f"{API_BASE}/query/boxes/{c['chunk_id']}")
                                    boxes_data = safe_json(boxes_resp)
                                    page_boxes = boxes_data.get("bboxes", {}).get(str(pg), [])

                                    highlighted = draw_boxes(img, page_boxes)
                                    st.image(
                                        highlighted,
                                        caption=f"Doc {c['doc_id']} – page {pg} (highlighted)",
                                    )
                            except Exception as e:
                                st.error(f"Page rendering failed: {e}", icon="❌")
        else:
            st.info("Ask a question to see the answer here.")
    except Exception as e:
        st.error(f"Unexpected error in answer/citations panel: {e}", icon="❌")
