"""Provider interface shared by every LLM backend."""

from abc import ABC, abstractmethod

from app.schemas import LLMQuestion, LLMQuizPayload

from .prompts import SYSTEM_PROMPT, build_user_prompt


class LLMProvider(ABC):
    """One LLM backend. Subclasses only implement transport; prompting and parsing live here."""

    name: str

    @abstractmethod
    def available(self) -> bool:
        """True if this provider has credentials configured."""

    @abstractmethod
    def _complete_json(self, system: str, user: str) -> str:
        """Return the model's raw JSON text. Raise on any failure."""

    def generate_questions(
        self, contexts: list[str], avoid: list[str] | None = None
    ) -> list[LLMQuestion]:
        raw = self._complete_json(SYSTEM_PROMPT, build_user_prompt(contexts, avoid))
        questions = LLMQuizPayload.model_validate_json(raw).questions
        if len(questions) != len(contexts):
            raise ValueError(
                f"{self.name} returned {len(questions)} questions, expected {len(contexts)}"
            )
        return questions
