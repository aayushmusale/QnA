import pytest

from app.config import settings
from app.errors import QuizGenerationError
from app.schemas import LLMQuestion
from app.services.quiz_generator import build_quiz, evidence_ok
from tests.corpus import TOPICS

# 5 contexts, 5 different topics; each question quotes the first sentence of its context.
EVIDENCE = [TOPICS[t][0] for t in TOPICS]
CONTEXTS = [f"{s} {TOPICS[t][1]}" for s, t in zip(EVIDENCE, TOPICS, strict=True)]
STEMS = [
    "What do plants turn sunlight into during photosynthesis?",
    "What causes a volcano to erupt at the surface?",
    "What kind of system is a galaxy held together by?",
    "What heats and cools regions through ocean movement?",
    "What does a compiler translate source code into?",
]


def q(i: int, **kw) -> LLMQuestion:
    base = dict(
        question=STEMS[i],
        options=["right", "wrong one", "wrong two", "wrong three"],
        correct_index=0,
        explanation="Because the text says so.",
        evidence_quote=EVIDENCE[i],
    )
    base.update(kw)
    return LLMQuestion(**base)


class FakeRouter:
    last_provider = "fake"

    def __init__(self, *batches):
        self.batches = list(batches)
        self.calls: list[tuple[list[str], list[str] | None]] = []

    def generate_questions(self, contexts, avoid=None):
        self.calls.append((list(contexts), avoid))
        return self.batches.pop(0)


def good():
    return [q(i) for i in range(5)]


def test_all_good_single_call():
    r = FakeRouter(good())
    quiz = build_quiz(CONTEXTS, router=r, seed=1)
    assert len(quiz.questions) == 5 and len(r.calls) == 1
    assert quiz.regenerated == 0 and quiz.warnings == []
    assert quiz.provider == "fake"


def test_bad_evidence_regenerates_only_that_question():
    batch = good()
    batch[2] = q(2, evidence_quote="a sentence the document never contained")
    r = FakeRouter(batch, [q(2)])
    quiz = build_quiz(CONTEXTS, router=r, seed=1)
    assert len(r.calls) == 2
    regen_contexts, avoid = r.calls[1]
    assert regen_contexts == [CONTEXTS[2]]
    assert STEMS[0] in avoid  # told not to repeat the good ones
    assert quiz.regenerated == 1 and quiz.warnings == []


def test_wrong_option_count_regenerated():
    batch = good()
    batch[0] = q(0, options=["only", "three", "options"])
    r = FakeRouter(batch, [q(0)])
    quiz = build_quiz(CONTEXTS, router=r, seed=1)
    assert all(len(x.options) == settings.num_options for x in quiz.questions)
    assert quiz.regenerated == 1


def test_duplicate_stem_regenerated_in_one_batch():
    batch = good()
    batch[3] = q(3, question=STEMS[1])  # same stem as question 2
    batch[4] = q(4, evidence_quote="made up quote")  # also bad -> same regen call
    r = FakeRouter(batch, [q(3), q(4)])
    quiz = build_quiz(CONTEXTS, router=r, seed=1)
    assert len(r.calls) == 2
    assert r.calls[1][0] == [CONTEXTS[3], CONTEXTS[4]]
    assert quiz.regenerated == 2
    assert len({x.question for x in quiz.questions}) == 5


def test_persistent_duplicate_is_accepted_with_warning():
    dup = good()
    dup[3] = q(3, question=STEMS[1])
    rounds = settings.max_fix_rounds
    r = FakeRouter(dup, *[[q(3, question=STEMS[1])] for _ in range(rounds)])
    quiz = build_quiz(CONTEXTS, router=r, seed=1)
    assert len(r.calls) == 1 + rounds
    assert len(quiz.questions) == 5
    assert len(quiz.warnings) == 1 and "Question 4" in quiz.warnings[0]


def test_persistent_structure_failure_raises():
    bad = good()
    bad[1] = q(1, correct_index=9)
    rounds = settings.max_fix_rounds
    r = FakeRouter(bad, *[[q(1, correct_index=9)] for _ in range(rounds)])
    with pytest.raises(QuizGenerationError) as exc:
        build_quiz(CONTEXTS, router=r)
    assert exc.value.status_code == 422


def test_persistent_bad_evidence_raises():
    bad = good()
    bad[1] = q(1, evidence_quote="invented")
    rounds = settings.max_fix_rounds
    r = FakeRouter(bad, *[[q(1, evidence_quote="invented")] for _ in range(rounds)])
    with pytest.raises(QuizGenerationError):
        build_quiz(CONTEXTS, router=r)


def test_option_labels_and_whitespace_cleaned():
    batch = good()
    batch[0] = q(
        0,
        options=["A. right", "B) wrong one", " C: wrong two ", "d - wrong three"],
        question="  " + STEMS[0] + "  ",
    )
    quiz = build_quiz(CONTEXTS, router=FakeRouter(batch), seed=1)
    first = quiz.questions[0]
    assert sorted(first.options) == ["right", "wrong one", "wrong three", "wrong two"]
    assert first.question == STEMS[0]


def test_banned_option_phrase_rejected():
    batch = good()
    batch[0] = q(0, options=["right", "wrong one", "wrong two", "All of the above"])
    r = FakeRouter(batch, [q(0)])
    quiz = build_quiz(CONTEXTS, router=r, seed=1)
    assert quiz.regenerated == 1


def test_shuffle_keeps_correct_answer_text():
    quiz = build_quiz(CONTEXTS, router=FakeRouter(good()), seed=7)
    assert all(x.options[x.correct_index] == "right" for x in quiz.questions)
    assert any(x.correct_index != 0 for x in quiz.questions)  # not all left in place


def test_shuffle_is_seedable():
    a = build_quiz(CONTEXTS, router=FakeRouter(good()), seed=3)
    b = build_quiz(CONTEXTS, router=FakeRouter(good()), seed=3)
    assert [x.options for x in a.questions] == [x.options for x in b.questions]


def test_evidence_matching_rules():
    ctx = "The  Calvin cycle uses ATP\nto fix carbon dioxide, into sugar. Other text follows here."
    assert evidence_ok(
        "the calvin cycle uses atp to fix carbon dioxide into sugar", ctx
    )  # case, punctuation, newline
    assert evidence_ok(
        '"The Calvin cycle uses ATP ... Other text follows"', ctx
    )  # ellipsis, quotes
    assert not evidence_ok("The Calvin cycle uses sunlight to fix carbon", ctx)  # altered words
    assert not evidence_ok("", ctx)
    assert not evidence_ok("...", ctx)


LONG_CORRECT = [
    "A very detailed and carefully worded correct answer with many extra words",
    "A shorter wrong option over here",
    "Another shorter wrong option now",
    "Third shorter wrong option again",
]
BALANCED = [
    "A similar sized correct answer about this",
    "A similar sized wrong option about that",
    "A similar sized wrong option on this",
    "A similar sized wrong option about it",
]


def test_length_bias_detected_and_regenerated():
    batch = good()
    batch[2] = q(2, options=LONG_CORRECT)
    r = FakeRouter(batch, [q(2, options=BALANCED)])
    quiz = build_quiz(CONTEXTS, router=r, seed=1)
    assert quiz.regenerated == 1 and quiz.warnings == []
    assert BALANCED[0] in quiz.questions[2].options


def test_length_bias_ignored_for_short_options():
    batch = good()
    batch[2] = q(2, options=["Thermohaline circulation", "Tides", "Waves", "Wind"])
    quiz = build_quiz(CONTEXTS, router=FakeRouter(batch), seed=1)
    assert quiz.regenerated == 0


def test_correct_option_not_longest_is_fine():
    batch = good()
    longer_wrong = [
        "Short right answer text",
        "A much much longer wrong option text here",
        "Medium wrong option text",
        "Another wrong text",
    ]
    batch[1] = q(1, options=longer_wrong)
    assert build_quiz(CONTEXTS, router=FakeRouter(batch), seed=1).regenerated == 0


def test_persistent_length_bias_is_accepted_with_warning():
    biased = good()
    biased[2] = q(2, options=LONG_CORRECT)
    rounds = settings.max_fix_rounds
    r = FakeRouter(biased, *[[q(2, options=LONG_CORRECT)] for _ in range(rounds)])
    quiz = build_quiz(CONTEXTS, router=r, seed=1)
    assert len(quiz.questions) == 5
    assert len(quiz.warnings) == 1 and "longer" in quiz.warnings[0]
