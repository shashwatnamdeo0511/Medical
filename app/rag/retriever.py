from typing import List, Optional

import numpy as np
from sentence_transformers import SentenceTransformer

from app.config import settings
from app.rag.build_index import Chunk, build_faiss_index, load_documents

_index = None
_chunks: Optional[List[Chunk]] = None
_model: Optional[SentenceTransformer] = None


def get_retriever() -> None:
    """Builds the FAISS index once (idempotent). Call at FastAPI startup."""
    global _index, _chunks, _model
    if _index is not None:
        return
    chunks = load_documents()
    _index, _chunks = build_faiss_index(chunks)
    _model = SentenceTransformer(settings.embedding_model)


def retrieve(query: str, k: int = settings.rag_top_k) -> List[str]:
    get_retriever()
    query_vec = _model.encode([query], convert_to_numpy=True).astype("float32")
    _, indices = _index.search(query_vec, min(k, len(_chunks)))
    return [f"[{_chunks[i].source}] {_chunks[i].text}" for i in indices[0] if i != -1]
