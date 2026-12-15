"""Per-document in-memory ChromaDB collection for chunk retrieval."""

import contextlib
import uuid

import chromadb
import numpy as np
from chromadb.config import Settings as ChromaSettings

_client = None
_BATCH = 1000


def _get_client():
    global _client
    if _client is None:
        _client = chromadb.EphemeralClient(settings=ChromaSettings(anonymized_telemetry=False))
    return _client


class ChunkStore:
    """One in-memory Chroma collection per uploaded document."""

    def __init__(self) -> None:
        self.name = f"doc-{uuid.uuid4().hex}"
        self._col = _get_client().create_collection(
            name=self.name, metadata={"hnsw:space": "cosine"}
        )

    def add(self, chunks: list[str], embeddings: np.ndarray) -> None:
        for start in range(0, len(chunks), _BATCH):
            end = start + _BATCH
            self._col.add(
                ids=[str(i) for i in range(start, min(end, len(chunks)))],
                documents=chunks[start:end],
                embeddings=embeddings[start:end].tolist(),
                metadatas=[{"idx": i} for i in range(start, min(end, len(chunks)))],
            )

    def count(self) -> int:
        return self._col.count()

    def neighbors(self, embedding: np.ndarray, n: int) -> list[tuple[int, str]]:
        """Nearest chunks to `embedding` as (chunk_index, text), closest first."""
        n = min(n, self.count())
        res = self._col.query(query_embeddings=[embedding.tolist()], n_results=n)
        return [
            (int(meta["idx"]), doc)
            for meta, doc in zip(res["metadatas"][0], res["documents"][0], strict=True)
        ]

    def delete(self) -> None:
        with contextlib.suppress(Exception):  # already deleted is fine
            _get_client().delete_collection(self.name)
