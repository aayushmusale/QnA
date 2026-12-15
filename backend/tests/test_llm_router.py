import json

import pytest

from app.errors import LLMUnavailableError
from app.services.llm.base import LLMProvider, build_user_prompt
from app.services.llm.router import LLMRouter

CONTEXTS = ["context one text", "context two text"]


def payload(n: int) -> str:
    return json.dumps(
        {
            "questions": [
                {
                    "question": f"Q{i}?",
                    "options": ["a", "b", "c", "d"],
                    "correct_index": 1,
                    "explanation": "because",
                    "evidence_quote": "context",
                }
                for i in range(n)
            ]
        }
    )


class FakeProvider(LLMProvider):
    def __init__(self, name: str, responses: list, has_key: bool = True):
        self.name = name
        self.responses = list(responses)  # str = return, Exception = raise
        self.has_key = has_key
        self.calls = 0

    def available(self) -> bool:
        return self.has_key

    def _complete_json(self, system: str, user: str) -> str:
        self.calls += 1
        r = self.responses.pop(0)
        if isinstance(r, Exception):
            raise r
        return r


def router(*providers, retries=1):
    return LLMRouter(list(providers), retries=retries, backoff=0)


def test_primary_succeeds():
    a, b = FakeProvider("a", [payload(2)]), FakeProvider("b", [payload(2)])
    r = router(a, b)
    qs = r.generate_questions(CONTEXTS)
    assert len(qs) == 2 and qs[0].correct_index == 1
    assert r.last_provider == "a"
    assert b.calls == 0


def test_last_provider_is_retried():
    a = FakeProvider("a", [RuntimeError("429"), payload(2)])
    r = router(a)  # single provider: no fallback, so it retries
    r.generate_questions(CONTEXTS)
    assert r.last_provider == "a" and a.calls == 2


def test_fast_failover_no_retry_on_primary():
    a = FakeProvider("gemini", [RuntimeError("503")])
    b = FakeProvider("groq", [payload(2)])
    r = router(a, b)
    qs = r.generate_questions(CONTEXTS)
    assert len(qs) == 2
    assert r.last_provider == "groq"
    assert a.calls == 1  # abandoned immediately, no wasted retry


def test_falls_back_on_invalid_json_and_wrong_count():
    a = FakeProvider("a", ["not json"])
    b = FakeProvider("b", [payload(1), payload(2)])  # wrong count, then good (retry on last)
    r = router(a, b)
    r.generate_questions(CONTEXTS)
    assert r.last_provider == "b" and b.calls == 2


def test_skips_provider_without_key():
    a = FakeProvider("a", [], has_key=False)
    b = FakeProvider("b", [payload(2)])
    r = router(a, b)
    r.generate_questions(CONTEXTS)
    assert a.calls == 0 and r.last_provider == "b"


def test_all_fail_raises_unavailable():
    a = FakeProvider("a", [RuntimeError("x")])
    b = FakeProvider("b", [RuntimeError("y")] * 2)
    with pytest.raises(LLMUnavailableError) as exc:
        router(a, b).generate_questions(CONTEXTS)
    assert exc.value.status_code == 503


def test_no_keys_configured():
    with pytest.raises(LLMUnavailableError) as exc:
        router(FakeProvider("a", [], has_key=False)).generate_questions(CONTEXTS)
    assert "API key" in exc.value.message


def test_prompt_contains_contexts_and_avoid_list():
    p = build_user_prompt(CONTEXTS, avoid=["What is X?"])
    assert "### Context 1" in p and "### Context 2" in p
    assert "context two text" in p and "What is X?" in p
