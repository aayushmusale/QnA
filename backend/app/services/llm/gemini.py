"""Google Gemini provider."""

from app.config import settings
from app.schemas import LLMQuizPayload

from .base import LLMProvider


class GeminiProvider(LLMProvider):
    name = "gemini"

    def __init__(self) -> None:
        self._client = None

    def available(self) -> bool:
        return bool(settings.gemini_api_key)

    def _get_client(self):
        if self._client is None:
            from google import genai
            from google.genai import types

            self._client = genai.Client(
                api_key=settings.gemini_api_key,
                http_options=types.HttpOptions(timeout=settings.llm_timeout_seconds * 1000),
            )
        return self._client

    def _complete_json(self, system: str, user: str) -> str:
        from google.genai import types

        resp = self._get_client().models.generate_content(
            model=settings.gemini_model,
            contents=user,
            config=types.GenerateContentConfig(
                system_instruction=system,
                temperature=settings.llm_temperature,
                response_mime_type="application/json",
                response_schema=LLMQuizPayload,
            ),
        )
        if not resp.text:
            raise RuntimeError("Gemini returned an empty response")
        return resp.text
