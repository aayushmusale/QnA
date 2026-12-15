"""Chunks a document, removes duplicate chunks and stores embeddings."""

from dataclasses import dataclass

import numpy as np

from app.config import settings

from .chunker import chunk_text
from .embedder import embed
from .vector_store import ChunkStore


@dataclass
class IndexedDoc:
    chunks: list[str]  # unique chunks only
    embeddings: np.ndarray  # (n_chunks, dim), normalized
    store: ChunkStore
    duplicate_ratio: float = 0.0


def _unique_indices(embeddings: np.ndarray, threshold: float) -> list[int]:
    """Greedy near-duplicate removal. Keeps the first occurrence of each chunk."""
    sim = embeddings @ embeddings.T  # normalized, so dot == cosine
    kept: list[int] = []
    for i in range(len(embeddings)):
        if not kept or float(sim[i, kept].max()) < threshold:
            kept.append(i)
    return kept


def index_document(text: str) -> IndexedDoc:
    """Chunk -> embed -> drop duplicate chunks -> store. Never rejects a document.

    Caller owns `store` and must call `store.delete()`.
    """
    chunks = chunk_text(text)
    embeddings = embed(chunks)

    kept = _unique_indices(embeddings, settings.duplicate_chunk_threshold)
    duplicate_ratio = 1 - len(kept) / len(chunks)
    chunks = [chunks[i] for i in kept]
    embeddings = embeddings[kept]

    store = ChunkStore()
    try:
        store.add(chunks, embeddings)
    except Exception:
        store.delete()
        raise
    return IndexedDoc(
        chunks=chunks, embeddings=embeddings, store=store, duplicate_ratio=duplicate_ratio
    )
