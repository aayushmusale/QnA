"""In-memory quiz sessions that keep answers on the server until submit."""

import secrets
import threading
import time
from collections import OrderedDict
from collections.abc import Callable
from dataclasses import dataclass

from app.config import settings
from app.errors import AppError
from app.schemas import LLMQuestion

MAX_SESSIONS = 1000  # hard cap so memory cannot grow without bound


@dataclass
class Session:
    questions: list[LLMQuestion]  # holds the answers; never leaves the server before submit
    created: float


class SessionStore:
    """In-memory quiz sessions with TTL. Single process only (fine for one local server)."""

    def __init__(self, ttl: int | None = None, clock: Callable[[], float] = time.monotonic):
        self._ttl = ttl
        self._clock = clock
        self._items: OrderedDict[str, Session] = OrderedDict()
        self._lock = threading.Lock()

    @property
    def ttl(self) -> int:
        return self._ttl if self._ttl is not None else settings.session_ttl_seconds

    def _purge(self, now: float) -> None:
        expired = [sid for sid, s in self._items.items() if now - s.created >= self.ttl]
        for sid in expired:
            del self._items[sid]
        while len(self._items) > MAX_SESSIONS:
            self._items.popitem(last=False)  # oldest first

    def create(self, questions: list[LLMQuestion]) -> str:
        sid = secrets.token_urlsafe(24)
        now = self._clock()
        with self._lock:
            self._items[sid] = Session(questions=questions, created=now)
            self._purge(now)  # after insert, so the cap holds exactly
        return sid

    def get(self, sid: str) -> Session:
        now = self._clock()
        with self._lock:
            self._purge(now)
            session = self._items.get(sid)
        if session is None:
            raise AppError("Quiz session expired or not found. Please upload your PDF again.", 404)
        return session

    def __len__(self) -> int:
        return len(self._items)


store = SessionStore()
