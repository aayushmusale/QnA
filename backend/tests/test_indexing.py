import numpy as np

from app.config import settings
from app.services.chunker import chunk_text
from app.services.embedder import embed
from app.services.indexer import index_document
from tests.corpus import make_text, paragraphs, topic_of


def test_chunk_sizes_and_count():
    chunks = chunk_text(make_text())
    assert len(chunks) >= settings.num_questions
    assert all(settings.min_chunk_chars <= len(c) <= settings.chunk_size for c in chunks)


def test_short_document_is_never_rejected():
    chunks = chunk_text("Short text. " * 30)
    assert len(chunks) >= 1
    assert chunk_text("Tiny.") == ["Tiny."]


def test_short_document_gets_smaller_chunks():
    text = "\n\n".join(paragraphs()[:6])  # ~2200 chars: 1 chunk at size 2000
    object.__setattr__(settings, "chunk_size", 2000)  # undo the conftest override
    chunks = chunk_text(text)
    assert len(chunks) >= settings.num_questions


def test_embeddings_normalized():
    vecs = embed(["hello world", "another sentence"])
    assert vecs.shape[0] == 2
    assert np.allclose(np.linalg.norm(vecs, axis=1), 1.0, atol=1e-4)


def test_index_and_neighbors_are_topical():
    doc = index_document(make_text())
    try:
        assert doc.store.count() == len(doc.chunks)
        assert doc.duplicate_ratio == 0

        first = doc.store.neighbors(doc.embeddings[0], n=2)
        assert first[0][0] == 0  # nearest to itself
        assert all(topic_of(text) == "photosynthesis" for _, text in first)

        last = len(doc.chunks) - 1
        near_last = doc.store.neighbors(doc.embeddings[last], n=2)
        assert near_last[0][0] == last
        assert all(topic_of(text) == "compiler" for _, text in near_last)
    finally:
        doc.store.delete()


def test_store_delete():
    doc = index_document(make_text())
    doc.store.delete()
    doc.store.delete()  # idempotent


def test_mostly_duplicate_document_is_accepted():
    para = paragraphs()[0]
    doc = index_document("\n\n".join([para] * 40))
    try:
        assert doc.duplicate_ratio > 0.9
        assert len(doc.chunks) >= 1
        assert doc.store.count() == len(doc.chunks)
    finally:
        doc.store.delete()


def test_some_duplicates_are_removed():
    paras = paragraphs()  # 15 unique paragraphs
    text = "\n\n".join(paras + paras[:5])  # 5 of 20 repeated = 25%
    doc = index_document(text)
    try:
        assert len(doc.chunks) == len(paras)
        assert 0.2 < doc.duplicate_ratio < 0.3
    finally:
        doc.store.delete()
