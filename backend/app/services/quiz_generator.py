"""Quality gate between the LLM and the user.

LLM output -> clean -> validate (structure, evidence, answer-length bias, duplicates)
-> regenerate only the failing questions -> shuffle options -> final quiz.
"""

import logging
import random
import re
from dataclasses import dataclass, field

from app.config import settings
from app.errors import QuizGenerationError
from app.schemas import LLMQuestion

from .embedder import embed

log = logging.getLogger(__name__)

# Issue kinds. Hard issues fail the request if they survive every fix round;
# soft issues are shipped with a warning, so a quiz is always produced.
STRUCTURE, EVIDENCE, DUPLICATE, LENGTH_BIAS = "structure", "evidence", "duplicate", "length_bias"
SOFT_ISSUES = {DUPLICATE, LENGTH_BIAS}

Issues = dict[int, tuple[str, str]]  # question index -> (kind, reason)

_OPTION_LABEL = re.compile(r"^\s*(?:[A-Da-d]|[1-4])\s?[.):\-]\s+")
_BANNED_OPTION_PHRASES = ("all of the above", "none of the above")


@dataclass
class GeneratedQuiz:
    questions: list[LLMQuestion]
    provider: str | None = None
    regenerated: int = 0
    warnings: list[str] = field(default_factory=list)


def _normalize(text: str) -> str:
    """Lowercase, drop punctuation and collapse whitespace, so PDF line breaks and quote styles
    do not affect matching."""
    return " ".join(re.sub(r"[\W_]+", " ", text.lower()).split())


def evidence_ok(quote: str, context: str) -> bool:
    """True if the quote appears in the context. An ellipsis splits a quote into parts that are
    each checked on their own."""
    parts = [_normalize(part) for part in re.split(r"\.{3}|…", quote)]
    parts = [part for part in parts if part]
    if not parts:
        return False
    normalized_context = _normalize(context)
    return all(part in normalized_context for part in parts)


def _clean(question: LLMQuestion) -> LLMQuestion:
    """Trim whitespace and strip option labels the LLM sometimes adds ("A. ", "2) ")."""
    return LLMQuestion(
        question=question.question.strip(),
        options=[_OPTION_LABEL.sub("", option).strip() for option in question.options],
        correct_index=question.correct_index,
        explanation=question.explanation.strip(),
        evidence_quote=question.evidence_quote.strip(),
    )


def _structure_problem(question: LLMQuestion) -> str | None:
    if not question.question:
        return "empty question"
    if len(question.options) != settings.num_options:
        return f"{len(question.options)} options, expected {settings.num_options}"
    if any(not option for option in question.options):
        return "empty option"
    if len({_normalize(option) for option in question.options}) != len(question.options):
        return "duplicate options"
    if not 0 <= question.correct_index < len(question.options):
        return "correct_index out of range"
    normalized = [_normalize(option) for option in question.options]
    if any(phrase in option for option in normalized for phrase in _BANNED_OPTION_PHRASES):
        return "banned option phrase"
    if not question.explanation:
        return "empty explanation"
    return None


def _has_length_bias(question: LLMQuestion) -> bool:
    """True if the correct option is the longest and clearly longer than the distractors."""
    lengths = [len(option) for option in question.options]
    correct = lengths.pop(question.correct_index)
    mean_distractor = sum(lengths) / len(lengths)
    return (
        mean_distractor >= settings.length_bias_min_chars
        and correct > max(lengths)
        and correct > settings.length_bias_ratio * mean_distractor
    )


def find_issues(questions: list[LLMQuestion], contexts: list[str]) -> Issues:
    """Return every question that fails a check, keyed by its index."""
    issues: Issues = {}
    for index, question in enumerate(questions):
        problem = _structure_problem(question)
        if problem:
            issues[index] = (STRUCTURE, problem)
        elif not evidence_ok(question.evidence_quote, contexts[index]):
            issues[index] = (EVIDENCE, "evidence quote not found in source")
        elif _has_length_bias(question):
            issues[index] = (LENGTH_BIAS, "correct option is noticeably longer than the others")

    _flag_similar_questions(questions, issues)
    return issues


def _flag_similar_questions(questions: list[LLMQuestion], issues: Issues) -> None:
    """Flag the later question of every pair whose stems are nearly identical."""
    candidates = [
        i for i in range(len(questions)) if issues.get(i, ("",))[0] not in (STRUCTURE, EVIDENCE)
    ]
    if len(candidates) < 2:
        return

    vectors = embed([questions[i].question for i in candidates])
    similarity = vectors @ vectors.T
    for a in range(len(candidates)):
        for b in range(a + 1, len(candidates)):
            later = candidates[b]
            if later not in issues and similarity[a, b] > settings.dedupe_threshold:
                issues[later] = (DUPLICATE, f"too similar to question {candidates[a] + 1}")


def _shuffle_options(question: LLMQuestion, rng: random.Random) -> LLMQuestion:
    """Shuffle option order and remap `correct_index`, since LLMs favor certain positions."""
    order = list(range(len(question.options)))
    rng.shuffle(order)
    return question.model_copy(
        update={
            "options": [question.options[i] for i in order],
            "correct_index": order.index(question.correct_index),
        }
    )


def build_quiz(contexts: list[str], router=None, seed: int | None = None) -> GeneratedQuiz:
    """Generate one validated question per context.

    Failing questions are regenerated together in a single batched LLM call per round, at most
    `settings.max_fix_rounds` times. Raises QuizGenerationError if a hard issue remains.
    """
    if router is None:
        from .llm import get_router

        router = get_router()

    questions = [_clean(q) for q in router.generate_questions(contexts)]
    regenerated = 0
    issues: Issues = {}

    for round_number in range(settings.max_fix_rounds + 1):
        issues = find_issues(questions, contexts)
        if not issues or round_number == settings.max_fix_rounds:
            break

        failing = sorted(issues)
        log.info("quality gate round %d: regenerating %s", round_number + 1, issues)
        replacements = router.generate_questions(
            [contexts[i] for i in failing],
            avoid=[question.question for question in questions],
        )
        for index, replacement in zip(failing, replacements, strict=True):
            questions[index] = _clean(replacement)
        regenerated += len(failing)

    hard_issues = {i: issue for i, issue in issues.items() if issue[0] not in SOFT_ISSUES}
    if hard_issues:
        log.error("quiz rejected after %d fix rounds: %s", settings.max_fix_rounds, hard_issues)
        raise QuizGenerationError()

    rng = random.Random(seed)
    return GeneratedQuiz(
        questions=[_shuffle_options(question, rng) for question in questions],
        provider=getattr(router, "last_provider", None),
        regenerated=regenerated,
        warnings=[f"Question {i + 1}: {reason}" for i, (_, reason) in sorted(issues.items())],
    )
