"""PDF upload validation and text extraction."""

import re
from dataclasses import dataclass

from app.config import settings
from app.errors import AppError


@dataclass(frozen=True)
class ParsedPdf:
    text: str
    page_count: int
    word_count: int


def validate_upload(data: bytes) -> None:
    """Cheap checks before touching the PDF parser."""
    if not data:
        raise AppError("Uploaded file is empty.")
    if len(data) > settings.max_upload_bytes:
        raise AppError("File exceeds 10 MB limit.", 413)
    # Magic bytes, not extension or client content-type (both spoofable).
    if not data[:1024].lstrip().startswith(b"%PDF"):
        raise AppError("Only PDF files are supported.", 415)


def extract_text(data: bytes) -> ParsedPdf:
    import pymupdf

    try:
        doc = pymupdf.open(stream=data, filetype="pdf")
    except Exception as exc:
        raise AppError("Could not read this PDF. It may be corrupted.") from exc

    with doc:
        if doc.needs_pass:
            raise AppError("Password-protected PDFs are not supported.")
        if doc.page_count == 0:
            raise AppError("PDF has no pages.")
        if doc.page_count > settings.max_pages:
            raise AppError(f"PDF has too many pages (max {settings.max_pages}).")
        pages = [page.get_text("text", sort=True) for page in doc]
        page_count = doc.page_count

    text = "\n\n".join(pages)
    text = text.replace("\x00", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()

    word_count = len(text.split())
    if word_count < settings.min_words:
        raise AppError(
            f"Not enough text ({word_count} words found, need at least {settings.min_words}). "
            "Scanned or image-only PDFs are not supported."
        )
    return ParsedPdf(text=text, page_count=page_count, word_count=word_count)


def parse_pdf(data: bytes) -> ParsedPdf:
    validate_upload(data)
    return extract_text(data)
