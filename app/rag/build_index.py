import os
from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple

os.environ.setdefault("HF_HUB_OFFLINE", "1")

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from app.config import settings


@dataclass
class Chunk:
    source: str
    text: str


def load_documents(kb_dir: str = settings.kb_dir) -> List[Chunk]:
    chunks: List[Chunk] = []
    for path in sorted(Path(kb_dir).glob("*.md")):
        content = path.read_text(encoding="utf-8")
        for paragraph in content.split("\n\n"):
            paragraph = paragraph.strip()
            if paragraph and not paragraph.startswith("#"):
                chunks.append(Chunk(source=path.name, text=paragraph))
    return chunks


def build_faiss_index(chunks: List[Chunk]) -> Tuple[faiss.Index, List[Chunk]]:
    model = SentenceTransformer(settings.embedding_model)
    embeddings = model.encode([c.text for c in chunks], convert_to_numpy=True)
    embeddings = np.asarray(embeddings, dtype="float32")
    index = faiss.IndexFlatL2(embeddings.shape[1])
    index.add(embeddings)
    return index, chunks
