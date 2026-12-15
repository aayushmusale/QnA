import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.main import app
from app.services.sessions import store
from tests.test_upload import make_pdf

client = TestClient(app)


def upload():
    res = client.post("/upload", files={"file": ("d.pdf", make_pdf(), "application/pdf")})
    assert res.status_code == 200, res.text
    return res.json()


def correct_answers(session_id: str) -> list[int]:
    return [q.correct_index for q in store.get(session_id).questions]


def test_upload_returns_five_questions_without_answers(fake_llm):
    body = upload()
    assert set(body) == {"session_id", "questions"}
    assert len(body["questions"]) == settings.num_questions
    for i, q in enumerate(body["questions"]):
        assert set(q) == {"id", "question", "options"}  # no correct_index, explanation, evidence
        assert q["id"] == i
        assert len(q["options"]) == settings.num_options
    assert "correct" not in str(body).lower().replace("correct answer", "")  # nothing leaks
    assert fake_llm.calls == 1


def test_questions_are_distinct():
    qs = upload()["questions"]
    assert len({q["question"] for q in qs}) == settings.num_questions


def test_all_correct():
    body = upload()
    res = client.post(
        "/submit",
        json={"session_id": body["session_id"], "answers": correct_answers(body["session_id"])},
    )
    assert res.status_code == 200, res.text
    r = res.json()
    assert (r["score"], r["total"], r["accuracy"]) == (5, 5, 100.0)
    assert all(x["is_correct"] for x in r["results"])


def test_mixed_score_and_review_details():
    body = upload()
    right = correct_answers(body["session_id"])
    answers = list(right)
    answers[1] = (right[1] + 1) % 4  # wrong
    answers[3] = (right[3] + 2) % 4  # wrong
    r = client.post("/submit", json={"session_id": body["session_id"], "answers": answers}).json()
    assert (r["score"], r["total"], r["accuracy"]) == (3, 5, 60.0)

    wrong = r["results"][1]
    assert wrong["is_correct"] is False
    assert wrong["selected_index"] == answers[1]
    assert wrong["correct_index"] == right[1]
    assert wrong["explanation"]
    assert r["results"][0]["is_correct"] is True


def test_unanswered_counts_wrong():
    body = upload()
    right = correct_answers(body["session_id"])
    answers = [right[0], None, None, right[3], right[4]]
    r = client.post("/submit", json={"session_id": body["session_id"], "answers": answers}).json()
    assert r["score"] == 3 and r["accuracy"] == 60.0
    assert r["results"][1]["selected_index"] is None and r["results"][1]["is_correct"] is False


def test_all_wrong_is_zero():
    body = upload()
    answers = [(c + 1) % 4 for c in correct_answers(body["session_id"])]
    r = client.post("/submit", json={"session_id": body["session_id"], "answers": answers}).json()
    assert (r["score"], r["accuracy"]) == (0, 0.0)


def test_resubmit_is_allowed_and_consistent():
    body = upload()
    payload = {"session_id": body["session_id"], "answers": correct_answers(body["session_id"])}
    assert (
        client.post("/submit", json=payload).json() == client.post("/submit", json=payload).json()
    )


def test_unknown_session():
    res = client.post("/submit", json={"session_id": "does-not-exist", "answers": [0] * 5})
    assert res.status_code == 404
    assert "expired or not found" in res.json()["detail"]


def test_wrong_answer_count():
    body = upload()
    res = client.post("/submit", json={"session_id": body["session_id"], "answers": [0, 1]})
    assert res.status_code == 400
    assert "Expected 5 answers" in res.json()["detail"]


@pytest.mark.parametrize("bad", [4, -1, 99])
def test_answer_out_of_range(bad):
    body = upload()
    res = client.post(
        "/submit", json={"session_id": body["session_id"], "answers": [0, 0, 0, 0, bad]}
    )
    assert res.status_code == 400


def test_malformed_submit_body():
    assert client.post("/submit", json={"session_id": "x", "answers": ["a"]}).status_code == 422
    assert client.post("/submit", json={}).status_code == 422


def test_bad_pdf_does_not_create_session():
    before = len(store)
    res = client.post("/upload", files={"file": ("x.pdf", b"not a pdf", "application/pdf")})
    assert res.status_code == 415
    assert len(store) == before


def test_sessions_are_independent():
    a, b = upload(), upload()
    assert a["session_id"] != b["session_id"]
    r = client.post(
        "/submit", json={"session_id": a["session_id"], "answers": correct_answers(a["session_id"])}
    )
    assert r.json()["score"] == 5
