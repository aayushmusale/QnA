"""Selects one distinct text context per question using topic clustering."""

import re
from dataclasses import dataclass

import numpy as np
from sklearn.cluster import KMeans

from app.config import settings

from .indexer import IndexedDoc


@dataclass(frozen=True)
class QuestionContext:
    cluster_id: int
    cluster_size: int  # chunks in the cluster (or sentences, for section-split contexts)
    chunk_indices: list[int]  # empty for section-split contexts
    representative: int  # sort key: chunk index, or section number
    text: str


_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+|\n+")


def _split_into_sections(doc: IndexedDoc, k: int) -> list[QuestionContext]:
    """Fallback for documents with fewer than k unique chunks: cut the text into k
    contiguous sections by sentence, so each question still gets different material.
    With fewer than k sentences, sentences are reused."""
    sentences: list[str] = []
    seen: set[str] = set()
    for chunk in doc.chunks:
        for s in _SENTENCE_SPLIT.split(chunk):
            s = s.strip()
            if s and s not in seen:  # chunk overlap repeats sentences
                seen.add(s)
                sentences.append(s)
    if not sentences:
        sentences = [" ".join(doc.chunks)]

    if len(sentences) >= k:
        groups = [list(g) for g in np.array_split(np.array(sentences, dtype=object), k)]
    else:
        groups = [[sentences[i % len(sentences)]] for i in range(k)]

    return [
        QuestionContext(
            cluster_id=i,
            cluster_size=len(g),
            chunk_indices=[],
            representative=i,
            text=" ".join(g),
        )
        for i, g in enumerate(groups)
    ]


def select_contexts(doc: IndexedDoc, k: int | None = None, seed: int = 42) -> list[QuestionContext]:
    """Return k contexts, one per question, as different from each other as the document allows.

    1. KMeans on chunk embeddings -> k topic clusters.
    2. Representative chunk per cluster = nearest to the centroid.
    3. RAG step: query the vector store around the representative and keep the nearest
       chunks that belong to the same cluster (no chunk is shared between questions).

    Documents too small to cluster (fewer than k unique chunks) fall back to k
    sentence-based sections, so a quiz can always be built.
    """
    k = k or settings.num_questions
    n_chunks = len(doc.chunks)
    if n_chunks < k:
        return _split_into_sections(doc, k)

    km = KMeans(n_clusters=k, n_init=10, random_state=seed)
    labels = km.fit_predict(doc.embeddings)
    if len(set(labels.tolist())) < k:
        return _split_into_sections(doc, k)

    contexts: list[QuestionContext] = []
    for cid in range(k):
        members = np.where(labels == cid)[0]
        dists = np.linalg.norm(doc.embeddings[members] - km.cluster_centers_[cid], axis=1)
        rep = int(members[int(np.argmin(dists))])

        # Over-fetch, then keep only same-cluster hits so contexts never overlap.
        hits = doc.store.neighbors(
            doc.embeddings[rep], n=min(n_chunks, settings.context_neighbors * 4)
        )
        chosen = [idx for idx, _ in hits if labels[idx] == cid][: settings.context_neighbors]
        if rep not in chosen:
            chosen = [rep, *chosen[: settings.context_neighbors - 1]]
        chosen.sort()  # reading order

        contexts.append(
            QuestionContext(
                cluster_id=cid,
                cluster_size=len(members),
                chunk_indices=chosen,
                representative=rep,
                text="\n\n".join(doc.chunks[i] for i in chosen),
            )
        )

    contexts.sort(key=lambda c: c.representative)  # questions follow document order
    return contexts
