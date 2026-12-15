"""End-to-end flow from PDF bytes to a validated list of questions."""

import logging

from app.schemas import LLMQuestion

from .diversity import select_contexts
from .indexer import index_document
from .pdf_parser import parse_pdf
from .quiz_generator import build_quiz

log = logging.getLogger(__name__)


def create_quiz_from_pdf(data: bytes, router=None) -> list[LLMQuestion]:
    """PDF bytes -> 5 validated questions (with answers; the caller must keep them server-side)."""
    parsed = parse_pdf(data)
    indexed = index_document(parsed.text)
    try:
        contexts = select_contexts(indexed)
    finally:
        indexed.store.delete()  # contexts are plain text now; the vector store is no longer needed

    quiz = build_quiz([c.text for c in contexts], router=router)
    log.info(
        "quiz built: pages=%d words=%d unique_chunks=%d dup=%.0f%% "
        "provider=%s regenerated=%d warnings=%s",
        parsed.page_count,
        parsed.word_count,
        len(indexed.chunks),
        indexed.duplicate_ratio * 100,
        quiz.provider,
        quiz.regenerated,
        quiz.warnings,
    )
    return quiz.questions
