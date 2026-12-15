import pytest

from app.config import settings
from app.main import app
from app.services.llm import get_router
from tests.fakes import EchoRouter

# Small chunks and a low word floor so compact test text behaves like a real document.
_OVERRIDES = {"chunk_size": 450, "chunk_overlap": 0, "min_chunk_chars": 200, "min_words": 500}


@pytest.fixture(autouse=True)
def small_test_settings():
    old = {k: getattr(settings, k) for k in _OVERRIDES}
    for k, v in _OVERRIDES.items():
        object.__setattr__(settings, k, v)
    yield
    for k, v in old.items():
        object.__setattr__(settings, k, v)


@pytest.fixture(autouse=True)
def fake_llm():
    """No test may call a real LLM API."""
    router = EchoRouter()
    app.dependency_overrides[get_router] = lambda: router
    yield router
    app.dependency_overrides.clear()
