# backend/services/ingest_faiss.py
import os
import uuid
import pickle
from typing import List, Dict
from dotenv import load_dotenv
from backend.services.analysis import (
    download_from_s3,
    extract_text_from_pdf_path
)
from sentence_transformers import SentenceTransformer
import faiss

load_dotenv()

FAISS_INDEX_FILE = os.getenv("FAISS_INDEX_FILE", "faiss_index.index")
EMBEDDING_MODEL_NAME = os.getenv("SENTENCE_TRANSFORMER_MODEL", "all-MiniLM-L6-v2")

embed_model = SentenceTransformer(EMBEDDING_MODEL_NAME)

# ---------- Load vector metadata list ----------
VECTOR_META_FILE = "faiss_vectors.pkl"
if os.path.exists(VECTOR_META_FILE):
    with open(VECTOR_META_FILE, "rb") as f:
        vector_metadata = pickle.load(f)
else:
    vector_metadata = []


def make_chunks(text: str, max_chars: int = 1500, overlap: int = 200):
    chunks = []
    start = 0
    idx = 0
    L = len(text)
    while start < L:
        end = min(start + max_chars, L)
        chunks.append({
            "chunk_index": idx,
            "text": text[start:end]
        })
        idx += 1
        if end == L:
            break
        start = end - overlap
    return chunks


def load_faiss_index(dim: int):
    if os.path.exists(FAISS_INDEX_FILE):
        return faiss.read_index(FAISS_INDEX_FILE)
    return faiss.IndexFlatL2(dim)


def save_faiss_index(index):
    faiss.write_index(index, FAISS_INDEX_FILE)


def ingest_document_from_s3(s3_key: str, doc_id: str = None, title: str = None):
    if not doc_id:
        doc_id = str(uuid.uuid4())

    # 1. Download PDF
    local_path = download_from_s3(s3_key)
    
    # 2. Extract text
    text = extract_text_from_pdf_path(local_path)

    # 3. Chunk
    chunks = make_chunks(text)

    # 4. Embeddings
    texts = [c["text"] for c in chunks]
    embeddings = embed_model.encode(texts, convert_to_numpy=True)

    dim = embeddings.shape[1]
    index = load_faiss_index(dim)

    # 5. Add vectors to FAISS
    index.add(embeddings.astype("float32"))

    # 6. Append metadata in same order
    for c in chunks:
        vector_metadata.append({
            "doc_id": doc_id,
            "s3_key": s3_key,
            "title": title or "",
            "chunk_index": c["chunk_index"],
            "text": c["text"]
        })

    # 7. Persist
    save_faiss_index(index)
    with open(VECTOR_META_FILE, "wb") as f:
        pickle.dump(vector_metadata, f)

    os.remove(local_path)

    return {
        "doc_id": doc_id,
        "s3_key": s3_key,
        "num_chunks": len(chunks)
    }
