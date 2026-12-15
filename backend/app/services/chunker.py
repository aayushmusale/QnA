"""Splits extracted PDF text into overlapping chunks for embedding."""

from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import settings

_MIN_CHUNK_SIZE = 200


def _split(text: str, size: int) -> list[str]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=size,
        chunk_overlap=min(settings.chunk_overlap, size // 10),
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = [c.strip() for c in splitter.split_text(text)]
    # Drop tiny fragments (page numbers, headers, trailing scraps).
    return [c for c in chunks if len(c) >= min(settings.min_chunk_chars, size // 3)]


def chunk_text(text: str) -> list[str]:
    """Split into chunks. Never fails: short documents get smaller chunks, and a very
    short one comes back as a single chunk (the caller splits it by sentence later)."""
    target = settings.num_questions
    size = settings.chunk_size
    best: list[str] = []
    while True:
        chunks = _split(text, size)
        if len(chunks) >= target:
            return chunks
        if len(chunks) > len(best):
            best = chunks
        if size // 2 < _MIN_CHUNK_SIZE:
            break
        size //= 2
    return best or [text.strip()]
