"""Live end-to-end check of retrieval, LLM generation and the quality gate.

Makes real API calls with the keys in .env. Run from backend/:

    python -m scripts.smoke_llm [gemini|groq] [sample|tiny]

With no provider it uses the normal fallback chain. `sample` is a five-topic text,
`tiny` is a two-sentence text.
"""

import sys
import time

from app.config import settings
from app.services.diversity import select_contexts
from app.services.indexer import index_document
from app.services.llm.router import PROVIDER_REGISTRY, LLMRouter
from app.services.quiz_generator import build_quiz
from tests.corpus import make_text

TINY_TEXT = (
    "The sun is a star at the center of our solar system. "
    "Water boils at 100 degrees Celsius at sea level."
)
OPTION_LABELS = "ABCD"


def main() -> None:
    args = sys.argv[1:]
    provider = next((arg for arg in args if arg in PROVIDER_REGISTRY), None)
    text = TINY_TEXT if "tiny" in args else make_text()
    names = [provider] if provider else settings.llm_providers
    router = LLMRouter([PROVIDER_REGISTRY[name]() for name in names])

    # The sample text is short, so use small chunks to get many of them.
    for key, value in {"chunk_size": 450, "chunk_overlap": 0, "min_chunk_chars": 200}.items():
        object.__setattr__(settings, key, value)

    document = index_document(text)
    try:
        contexts = select_contexts(document)
    finally:
        document.store.delete()

    started = time.time()
    quiz = build_quiz([context.text for context in contexts], router=router)
    elapsed = time.time() - started

    print(
        f"provider: {quiz.provider}  time: {elapsed:.1f}s  "
        f"regenerated: {quiz.regenerated}  warnings: {quiz.warnings}"
    )
    for number, question in enumerate(quiz.questions, 1):
        print(f"\nQ{number}. {question.question}")
        for index, option in enumerate(question.options):
            marker = "*" if index == question.correct_index else " "
            print(f"   {marker} {OPTION_LABELS[index]}. {option}")
        print(f"   why: {question.explanation}")


if __name__ == "__main__":
    main()
