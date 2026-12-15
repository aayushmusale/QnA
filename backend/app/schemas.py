"""Pydantic models for LLM output and for the HTTP API."""

from pydantic import BaseModel


# LLM output. Deliberately plain: Gemini's response_schema rejects richer constraints,
# so real validation happens in the quality gate (services/quiz_generator.py).
class LLMQuestion(BaseModel):
    question: str
    options: list[str]
    correct_index: int
    explanation: str
    evidence_quote: str


class LLMQuizPayload(BaseModel):
    questions: list[LLMQuestion]


# HTTP API.
class PublicQuestion(BaseModel):
    """What the browser sees before submit. No answer, no explanation."""

    id: int
    question: str
    options: list[str]


class UploadResponse(BaseModel):
    session_id: str
    questions: list[PublicQuestion]


class SubmitRequest(BaseModel):
    session_id: str
    # One entry per question, in order. null = left unanswered.
    answers: list[int | None]


class QuestionResult(BaseModel):
    id: int
    question: str
    options: list[str]
    selected_index: int | None
    correct_index: int
    is_correct: bool
    explanation: str


class SubmitResponse(BaseModel):
    score: int
    total: int
    accuracy: float  # percent, 0-100, one decimal
    results: list[QuestionResult]
