"""Groq provider, used as the fallback."""

from app.config import settings

from .base import LLMProvider


class GroqProvider(LLMProvider):
    name = "groq"

    def __init__(self) -> None:
        self._client = None

    def available(self) -> bool:
        return bool(settings.groq_api_key)

    def _get_client(self):
        if self._client is None:
            from groq import Groq

            self._client = Groq(api_key=settings.groq_api_key, timeout=settings.llm_timeout_seconds)
        return self._client

    def _complete_json(self, system: str, user: str) -> str:
        options = {}
        if settings.groq_reasoning_effort:
            options["reasoning_effort"] = settings.groq_reasoning_effort

        resp = self._get_client().chat.completions.create(
            model=settings.groq_model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=settings.llm_temperature,
            max_completion_tokens=settings.llm_max_output_tokens,
            response_format={"type": "json_object"},
            **options,
        )
        content = resp.choices[0].message.content
        if not content:
            raise RuntimeError("Groq returned an empty response")
        return content
