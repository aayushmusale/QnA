import pymupdf
from fastapi.testclient import TestClient

from app.config import settings
from app.main import app
from tests.corpus import TOPICS

client = TestClient(app)

LINE = "The mitochondria is the organelle that produces most of the cell energy supply today"


def make_pdf(
    pages: int = 10, lines_per_page: int = 6, text: str | None = None, encrypt: bool = False
) -> bytes:
    """Page p covers topic p % 5 with its own sentences, so the whole PDF has unique content."""
    topics = list(TOPICS.values())
    doc = pymupdf.open()
    for p in range(pages):
        page = doc.new_page()
        sentences = topics[p % len(topics)]
        start = (p // len(topics)) * lines_per_page
        for i in range(lines_per_page):
            line = text or sentences[(start + i) % len(sentences)]
            page.insert_text((40, 40 + i * 14), line, fontsize=8)
    if encrypt:
        return doc.tobytes(
            encryption=pymupdf.PDF_ENCRYPT_AES_256, user_pw="secret", owner_pw="owner"
        )
    return doc.tobytes()


def post(data: bytes, name: str = "doc.pdf"):
    return client.post("/upload", files={"file": (name, data, "application/pdf")})


def test_valid_pdf():
    res = post(make_pdf())
    assert res.status_code == 200, res.text
    assert len(res.json()["questions"]) == settings.num_questions


def test_repeated_single_sentence_still_accepted():
    res = post(make_pdf(text=LINE))
    assert res.status_code == 200, res.text
    assert len(res.json()["questions"]) == settings.num_questions


def test_too_few_words():
    res = post(make_pdf(pages=1, lines_per_page=5))
    assert res.status_code == 400
    assert "Not enough text" in res.json()["detail"]


def test_image_only_pdf_rejected():
    doc = pymupdf.open()
    page = doc.new_page()
    page.draw_rect(pymupdf.Rect(50, 50, 300, 300), fill=(0, 0, 0))
    res = post(doc.tobytes())
    assert res.status_code == 400
    assert "Scanned" in res.json()["detail"]


def test_not_a_pdf_even_with_pdf_name():
    res = post(b"hello this is plain text", name="fake.pdf")
    assert res.status_code == 415


def test_empty_file():
    res = post(b"")
    assert res.status_code == 400


def test_oversize():
    object.__setattr__(settings, "max_upload_bytes", 1000)
    try:
        res = post(make_pdf())
    finally:
        object.__setattr__(settings, "max_upload_bytes", 10 * 1024 * 1024)
    assert res.status_code == 413
    assert "10 MB" in res.json()["detail"]


def test_corrupted_pdf():
    res = post(b"%PDF-1.7\n" + b"garbage" * 50)
    assert res.status_code == 400
    assert "corrupted" in res.json()["detail"].lower() or "pages" in res.json()["detail"].lower()


def test_password_protected():
    res = post(make_pdf(encrypt=True))
    assert res.status_code == 400
    assert "Password" in res.json()["detail"]


def test_too_many_pages():
    object.__setattr__(settings, "max_pages", 3)
    try:
        res = post(make_pdf(pages=6))
    finally:
        object.__setattr__(settings, "max_pages", 300)
    assert res.status_code == 400
    assert "too many pages" in res.json()["detail"]
