from dataclasses import dataclass
from typing import Dict, List, Optional

from sentence_transformers import SentenceTransformer

from app.config import settings
from app.rag.build_index import Chunk, build_faiss_index, load_documents

_shared_model: Optional[SentenceTransformer] = None


@dataclass
class _RetrieverEntry:
    index: object
    chunks: List[Chunk]


_registry: Dict[str, _RetrieverEntry] = {}


def _get_shared_model() -> SentenceTransformer:
    global _shared_model
    if _shared_model is None:
        _shared_model = SentenceTransformer(settings.embedding_model)
    return _shared_model


def get_retriever(kb_dir: str = settings.kb_dir) -> None:
    """Builds the FAISS index for `kb_dir` once (idempotent). Call at FastAPI startup."""
    if kb_dir in _registry:
        return
    chunks = load_documents(kb_dir)
    index, chunks = build_faiss_index(chunks)
    _registry[kb_dir] = _RetrieverEntry(index=index, chunks=chunks)
    _get_shared_model()


def retrieve(query: str, k: int = settings.rag_top_k, kb_dir: str = settings.kb_dir) -> List[str]:
    get_retriever(kb_dir)
    entry = _registry[kb_dir]
    if not entry.chunks:
        return []
    query_vec = _get_shared_model().encode([query], convert_to_numpy=True).astype("float32")
    _, indices = entry.index.search(query_vec, min(k, len(entry.chunks)))
    return [f"[{entry.chunks[i].source}] {entry.chunks[i].text}" for i in indices[0] if i != -1]
