# backend/services/retrieval.py
import os
import pickle
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss

FAISS_INDEX_FILE = os.getenv("FAISS_INDEX_FILE", "faiss_index.index")
METADATA_FILE = os.getenv("FAISS_METADATA_FILE", "faiss_metadata.pkl")
EMBEDDING_MODEL_NAME = os.getenv("SENTENCE_TRANSFORMER_MODEL", "all-MiniLM-L6-v2")

# load model and metadata once
embed_model = SentenceTransformer(EMBEDDING_MODEL_NAME)
if os.path.exists(METADATA_FILE):
    with open(METADATA_FILE, "rb") as f:
        metadata_store = pickle.load(f)
else:
    metadata_store = {}

def load_faiss_index():
    if os.path.exists(FAISS_INDEX_FILE):
        return faiss.read_index(FAISS_INDEX_FILE)
    else:
        return None

faiss_index = load_faiss_index()

def retrieve(query: str, top_k: int = 5):
    if faiss_index is None:
        return []
    q_vec = embed_model.encode([query], convert_to_numpy=True).astype("float32")
    D, I = faiss_index.search(q_vec, top_k)
    results = []
    for dist, idx in zip(D[0], I[0]):
        if idx < 0:
            continue
        # FAISS returns integer positions — we need to map to our metadata keys.
        # If you used sequential inserts, metadata keys were appended in same order.
        # We'll map via order: metadata_store keys -> list
        keys = list(metadata_store.keys())
        if idx >= len(keys):
            continue
        k = keys[idx]
        meta = metadata_store[k]
        meta_copy = dict(meta)
        meta_copy.update({"_faiss_id": idx, "score": float(dist), "chunk_id": k})
        results.append(meta_copy)
    return results
