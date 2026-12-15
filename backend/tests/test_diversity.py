import pytest

from app.config import settings
from app.services.diversity import select_contexts
from app.services.indexer import index_document
from tests.corpus import TOPICS, make_text, topic_of


@pytest.fixture(scope="module")
def doc():
    # Module-scoped, so apply the same small-chunk overrides as conftest by hand.
    old = {k: getattr(settings, k) for k in ("chunk_size", "chunk_overlap", "min_chunk_chars")}
    for k, v in {"chunk_size": 450, "chunk_overlap": 0, "min_chunk_chars": 200}.items():
        object.__setattr__(settings, k, v)
    d = index_document(make_text())
    yield d
    d.store.delete()
    for k, v in old.items():
        object.__setattr__(settings, k, v)


def test_five_contexts_five_distinct_topics(doc):
    contexts = select_contexts(doc)
    assert len(contexts) == settings.num_questions
    topics = [topic_of(c.text) for c in contexts]
    assert len(set(topics)) == settings.num_questions, topics


def test_contexts_do_not_share_chunks(doc):
    contexts = select_contexts(doc)
    all_idx = [i for c in contexts for i in c.chunk_indices]
    assert len(all_idx) == len(set(all_idx))
    assert all(c.representative in c.chunk_indices for c in contexts)
    assert all(len(c.chunk_indices) <= settings.context_neighbors for c in contexts)


def test_contexts_in_document_order(doc):
    reps = [c.representative for c in select_contexts(doc)]
    assert reps == sorted(reps)


def test_deterministic(doc):
    a = [c.chunk_indices for c in select_contexts(doc)]
    b = [c.chunk_indices for c in select_contexts(doc)]
    assert a == b


def test_fewer_topics_still_gives_five_contexts():
    """2 real topics: questions come from subsections of them."""
    two = {k: TOPICS[k] for k in ("photosynthesis", "volcano")}
    d = index_document(make_text(two))  # 6 unique chunks
    try:
        contexts = select_contexts(d)
        assert len(contexts) == settings.num_questions
        all_idx = [i for c in contexts for i in c.chunk_indices]
        assert len(all_idx) == len(set(all_idx))
    finally:
        d.store.delete()


def _five_distinct(contexts):
    return (
        len(contexts) == settings.num_questions
        and len({c.text for c in contexts}) == settings.num_questions
    )


def test_heavily_duplicated_document_still_gives_five_contexts():
    from tests.corpus import paragraphs

    paras = paragraphs()[:3]  # 3 unique chunks, then lots of copies
    d = index_document("\n\n".join(paras + paras[:1] * 30))
    try:
        assert len(d.chunks) < settings.num_questions
        assert _five_distinct(select_contexts(d))
    finally:
        d.store.delete()


def test_single_paragraph_document_split_by_sentence():
    from tests.corpus import TOPICS

    d = index_document(" ".join(TOPICS["galaxy"][:8]))  # one chunk, 8 sentences
    try:
        contexts = select_contexts(d)
        assert _five_distinct(contexts)
        assert all(c.chunk_indices == [] for c in contexts)
    finally:
        d.store.delete()


def test_tiny_document_reuses_sentences():
    d = index_document("The sun is a star. Water boils at 100 degrees Celsius.")
    try:
        contexts = select_contexts(d)
        assert len(contexts) == settings.num_questions
        assert all(c.text for c in contexts)
    finally:
        d.store.delete()
