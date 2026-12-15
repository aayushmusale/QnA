"""Application settings: limits, quiz shape, retrieval tuning and LLM configuration."""

import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

load_dotenv()


def _csv(value: str) -> list[str]:
    return [v.strip().lower() for v in value.split(",") if v.strip()]


@dataclass(frozen=True)
class Settings:
    # Upload limits
    max_upload_bytes: int = 10 * 1024 * 1024  # 10 MB
    max_pages: int = 300
    min_words: int = 100  # floor only to reject empty / scanned PDFs, not to limit short docs

    # Quiz shape
    num_questions: int = 5
    num_options: int = 4

    # Chunking (chars; ~4 chars per token)
    chunk_size: int = 2000
    chunk_overlap: int = 200
    min_chunk_chars: int = 300
    context_neighbors: int = 2  # chunks per question context (incl. representative)

    # Embeddings / dedupe
    embed_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    dedupe_threshold: float = 0.85  # question-stem cosine similarity
    max_fix_rounds: int = 2

    # Answer-length bias: a correct option much longer than the others is an easy tell.
    length_bias_ratio: float = 1.3
    length_bias_min_chars: int = 30  # ignore short options, where length varies naturally
    # Chunk-level duplicate detection (repeated headers, copy-pasted pages).
    duplicate_chunk_threshold: float = 0.95

    # Sessions
    session_ttl_seconds: int = 3600

    # LLM
    gemini_api_key: str = field(default_factory=lambda: os.getenv("GEMINI_API_KEY", ""))
    groq_api_key: str = field(default_factory=lambda: os.getenv("GROQ_API_KEY", ""))
    gemini_model: str = field(default_factory=lambda: os.getenv("GEMINI_MODEL", "gemini-3.6-flash"))
    groq_model: str = field(default_factory=lambda: os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"))
    llm_providers: list[str] = field(
        default_factory=lambda: _csv(os.getenv("LLM_PROVIDERS", "gemini,groq"))
    )
    # gpt-oss models spend hidden reasoning tokens first; low effort keeps output short and fast.
    # Set GROQ_REASONING_EFFORT to an empty value for Groq models that do not support it.
    groq_reasoning_effort: str = field(
        default_factory=lambda: os.getenv("GROQ_REASONING_EFFORT", "low")
    )
    llm_max_output_tokens: int = 8192
    llm_temperature: float = 0.4
    llm_timeout_seconds: int = 20

    frontend_origin: str = field(
        default_factory=lambda: os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")
    )


settings = Settings()
