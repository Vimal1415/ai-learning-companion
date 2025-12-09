from fastapi import FastAPI, UploadFile, File, HTTPException
import tempfile
import os
import re
from pydantic import BaseModel
from dotenv import load_dotenv
load_dotenv()

# Import Services
from backend.services.upload import upload_file_to_s3
from backend.services.analysis import extract_text_from_pdf_path
from backend.services.ingest import (
    ingest_document_from_s3,
    FAISS_INDEX_FILE,
    embed_model,
    vector_metadata,
)

import faiss
import numpy as np

# GROQ LLM
from groq import Groq
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# IMPORT QUIZ ROUTER ✅
from backend.routers.quiz_router import router as quiz_router

app = FastAPI(title="AI Learning Companion Backend (Integrated Modules)")

# ------------------------- Utility Helpers -------------------------

REF_LINE_RE = re.compile(r'^\s*\[?\d+\]?\.??\s*')
REFERENCES_SEP_RE = re.compile(r'^\s*references\s*$', re.IGNORECASE)

def clean_chunk_text(text: str) -> str:
    lines = text.splitlines()
    out = []
    for line in lines:
        s = line.strip()
        if not s:
            out.append("")
            continue
        if REF_LINE_RE.fullmatch(s):
            continue
        if s.lower().startswith("available online"):
            continue
        if len(s) < 40 and ("©" in s or "license" in s.lower()):
            continue
        if REFERENCES_SEP_RE.match(s):
            break
        out.append(line)
    cleaned = "\n".join(out).strip()
    cleaned = re.sub(r'\n{3,}', '\n\n', cleaned)
    return cleaned

def merge_adjacent_small_chunks(hits, min_chars=400):
    if not hits:
        return hits
    merged = []
    cur = hits[0].copy()
    for h in hits[1:]:
        same_doc = (h.get("s3_key") == cur.get("s3_key"))
        contiguous = (h.get("chunk_index") == cur.get("chunk_index") + 1)
        if same_doc and contiguous and (len(cur["text"]) < min_chars or len(h["text"]) < min_chars):
            cur = {
                "doc_id": cur.get("doc_id"),
                "s3_key": cur.get("s3_key"),
                "chunk_index": cur.get("chunk_index"),
                "text": cur.get("text", "") + "\n\n" + h.get("text", "")
            }
        else:
            merged.append(cur)
            cur = h.copy()
    merged.append(cur)
    return merged

def remove_duplicate_texts(hits):
    seen = set()
    uniq = []
    for h in hits:
        t = (h.get("text") or "").strip()
        if not t:
            continue
        key = t[:200]
        if key in seen:
            continue
        seen.add(key)
        uniq.append(h)
    return uniq

def build_prompt_for_qa(ctx: str, question: str, max_chars=30000):
    if len(ctx) > max_chars:
        first = ctx[: max_chars // 2]
        last = ctx[- (max_chars // 2):]
        ctx = first + "\n\n... [MIDDLE OMITTED] ...\n\n" + last
    return (
        "You are an expert tutor. Answer using ONLY this context. "
        "If answer not present, say: 'Not found in the document.'\n\n"
        f"Context:\n{ctx}\n\n"
        f"Question: {question}\n\nAnswer:"
    )

def build_prompt_for_summary(ctx: str, word_limit=None, max_chars=30000):
    if len(ctx) > max_chars:
        first = ctx[: max_chars // 2]
        last = ctx[- (max_chars // 2):]
        ctx = first + "\n\n... [MIDDLE OMITTED] ...\n\n" + last
    w = f" Keep it around {word_limit} words." if word_limit else ""
    return (
        "You are an expert summarizer. Summarize ONLY using the provided content." + w + "\n\n"
        f"Content:\n{ctx}\n\nSummary:"
    )

def semantic_search(query: str, top_k: int):
    if not os.path.exists(FAISS_INDEX_FILE):
        return []
    index = faiss.read_index(FAISS_INDEX_FILE)
    q_emb = embed_model.encode([query], convert_to_numpy=True).astype("float32")
    D, I = index.search(q_emb, top_k)
    hits = []
    for dist, idx in zip(D[0], I[0]):
        if idx < len(vector_metadata):
            h = vector_metadata[idx].copy()
            h["score"] = float(dist)
            hits.append(h)
    hits = sorted(hits, key=lambda x: x["score"])
    return hits

def sample_chunks(hits, max_samples=10):
    if len(hits) <= max_samples:
        return hits
    return hits[:max_samples]

# ------------------------- Request Models -------------------------

class IngestRequest(BaseModel):
    s3_key: str
    doc_id: str | None = None
    title: str | None = None

class QueryRequest(BaseModel):
    query: str
    top_k: int = 5
    max_chunks: int = 10

# ------------------------- Endpoints -------------------------

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(400, "PDF required")

    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        tmp.write(await file.read())
        path = tmp.name

    try:
        s3_url = upload_file_to_s3(path, file.filename)
        preview = extract_text_from_pdf_path(path)[:500]
        return {"status": "success", "file_url": s3_url, "s3_key": file.filename, "preview": preview}
    finally:
        os.remove(path)

@app.post("/ingest")
async def ingest(req: IngestRequest):
    try:
        result = ingest_document_from_s3(req.s3_key, req.doc_id, req.title)
        return {"status": "ok", "result": result}
    except Exception as e:
        raise HTTPException(500, str(e))

@app.post("/query")
async def query_doc(req: QueryRequest):
    q = req.query.strip()
    if not q:
        raise HTTPException(400, "query required")

    is_summary = ("summarize" in q.lower()) or ("summary" in q.lower())

    if is_summary:
        hits = [h.copy() for h in vector_metadata]
        for h in hits:
            h["text"] = clean_chunk_text(h.get("text", ""))
        hits = remove_duplicate_texts(hits)
        hits = merge_adjacent_small_chunks(hits)
        sampled = sample_chunks(hits, 10)
        ctx = "\n\n".join([f"CHUNK {h['chunk_index']}\n{h['text']}" for h in sampled])
        prompt = build_prompt_for_summary(ctx)
    else:
        hits = semantic_search(q, top_k=50)
        for h in hits:
            h["text"] = clean_chunk_text(h.get("text", ""))
        hits = remove_duplicate_texts(hits)
        hits = merge_adjacent_small_chunks(hits)
        sampled = sample_chunks(hits, 10)
        ctx = "\n\n".join([f"CHUNK {h['chunk_index']}\n{h['text']}" for h in sampled])
        prompt = build_prompt_for_qa(ctx, q)

    try:
        resp = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}]
        )
        answer = resp.choices[0].message.content
    except Exception as e:
        raise HTTPException(500, f"LLM Error: {e}")

    return {
        "answer": answer,
        "sources": [{"chunk_index": h.get("chunk_index"), "snippet": h.get("text")[:300]} for h in sampled]
    }

# ------------------------- Include Quiz Router -------------------------
app.include_router(quiz_router, prefix="/quiz", tags=["Quiz"])

# ------------------------- Health Check -------------------------
@app.get("/")
def root():
    return {"message": "Backend Running (Integrated Modules Version)"}
