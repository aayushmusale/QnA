"""Tries providers in order and fails over when one is unavailable."""

import logging
import time

from app.config import settings
from app.errors import LLMUnavailableError
from app.schemas import LLMQuestion

from .base import LLMProvider
from .gemini import GeminiProvider
from .groq_provider import GroqProvider

log = logging.getLogger(__name__)

PROVIDER_REGISTRY: dict[str, type[LLMProvider]] = {
    "gemini": GeminiProvider,
    "groq": GroqProvider,
}


class LLMRouter:
    """Try providers in order. A failing provider is abandoned immediately when another one is
    left (fast failover, since an overloaded API rarely recovers in seconds). The last provider
    gets `retries` extra attempts, so a single-provider setup still retries."""

    def __init__(self, providers: list[LLMProvider], retries: int = 1, backoff: float = 2.0):
        self.providers = providers
        self.retries = retries
        self.backoff = backoff
        self.last_provider: str | None = None  # which provider served the last call

    def generate_questions(
        self, contexts: list[str], avoid: list[str] | None = None
    ) -> list[LLMQuestion]:
        usable = [p for p in self.providers if p.available()]
        if not usable:
            raise LLMUnavailableError(
                "No LLM API key configured. Set GEMINI_API_KEY or GROQ_API_KEY."
            )

        for n, provider in enumerate(usable):
            is_last = n == len(usable) - 1
            attempts = self.retries + 1 if is_last else 1
            for attempt in range(attempts):
                try:
                    questions = provider.generate_questions(contexts, avoid)
                    self.last_provider = provider.name
                    return questions
                except Exception as exc:
                    log.warning(
                        "%s attempt %d failed: %s: %s",
                        provider.name,
                        attempt + 1,
                        type(exc).__name__,
                        str(exc)[:300],
                    )
                    if attempt < attempts - 1:
                        time.sleep(self.backoff * (attempt + 1))
            if not is_last:
                log.warning("falling back from %s", provider.name)

        raise LLMUnavailableError()


_router: LLMRouter | None = None


def get_router() -> LLMRouter:
    global _router
    if _router is None:
        providers = [
            PROVIDER_REGISTRY[n]() for n in settings.llm_providers if n in PROVIDER_REGISTRY
        ]
        _router = LLMRouter(providers)
    return _router
