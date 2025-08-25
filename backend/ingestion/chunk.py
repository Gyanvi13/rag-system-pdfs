from typing import List, Dict


def simple_chunks(lines: List[Dict], max_chars=1000, overlap=150):
    """lines: [{text, page, bboxes:[...] }] -> chunks with merged text & bboxes per page"""
    doc = "\n".join(l["text"] for l in lines)
    chunks = []
    start = 0
    while start < len(doc):
        end = min(len(doc), start + max_chars)
        # find nearest newline boundary
        cut = doc.rfind("\n", start, end)
        if cut == -1 or cut <= start + 200:
             cut = end
        chunk_text = doc[start:cut]
        # collect bboxes from lines that intersect [start,cut)
        bmap = {}
        cursor = 0
        for ln in lines:
            ln_start, ln_end = cursor, cursor + len(ln["text"]) + 1 # +\n
            if ln_end <= start or ln_start >= cut:
               cursor = ln_end
               continue
            for pg, boxes in ln.get("bboxes_by_page", {}).items():
                bmap.setdefault(str(pg), [])
                bmap[str(pg)].extend(boxes)
            cursor = ln_end
        chunks.append({"text": chunk_text, "bboxes": bmap})
        start = max(cut - overlap, 0) if cut < len(doc) else cut
    return chunks