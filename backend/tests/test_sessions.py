import pytest

from app.errors import AppError
from app.schemas import LLMQuestion
from app.services import sessions as sessions_module
from app.services.sessions import SessionStore

Q = [
    LLMQuestion(
        question="q",
        options=["a", "b", "c", "d"],
        correct_index=0,
        explanation="e",
        evidence_quote="x",
    )
]


class Clock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


def test_create_and_get():
    s = SessionStore(ttl=100, clock=Clock())
    sid = s.create(Q)
    assert s.get(sid).questions == Q
    assert len(sid) >= 24


def test_unknown_id_404():
    with pytest.raises(AppError) as exc:
        SessionStore(ttl=100).get("nope")
    assert exc.value.status_code == 404


def test_expiry():
    clock = Clock()
    s = SessionStore(ttl=100, clock=clock)
    sid = s.create(Q)
    clock.t = 99
    s.get(sid)
    clock.t = 100
    with pytest.raises(AppError):
        s.get(sid)
    assert len(s) == 0


def test_ids_are_unique():
    s = SessionStore(ttl=100)
    assert len({s.create(Q) for _ in range(50)}) == 50


def test_cap_evicts_oldest(monkeypatch):
    monkeypatch.setattr(sessions_module, "MAX_SESSIONS", 3)
    s = SessionStore(ttl=100, clock=Clock())
    ids = [s.create(Q) for _ in range(5)]
    assert len(s) == 3
    with pytest.raises(AppError):
        s.get(ids[0])
    s.get(ids[-1])
