"""FastAPI application: PDF upload, quiz scoring and health endpoints."""

import logging

from fastapi import Depends, FastAPI, File, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.errors import AppError
from app.schemas import (
    PublicQuestion,
    QuestionResult,
    SubmitRequest,
    SubmitResponse,
    UploadResponse,
)
from app.services.llm import get_router
from app.services.pipeline import create_quiz_from_pdf
from app.services.sessions import store

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")

app = FastAPI(title="PDF Quiz RAG", version="0.7.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(AppError)
async def app_error_handler(_: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})


@app.post("/upload", response_model=UploadResponse)
def upload(file: UploadFile = File(...), router=Depends(get_router)) -> UploadResponse:
    """Upload a PDF, get 5 questions. Answers and explanations stay on the server until /submit."""
    # Read one byte past the limit so oversize is detected without loading a huge file.
    data = file.file.read(settings.max_upload_bytes + 1)
    questions = create_quiz_from_pdf(data, router=router)
    session_id = store.create(questions)
    return UploadResponse(
        session_id=session_id,
        questions=[
            PublicQuestion(id=i, question=q.question, options=q.options)
            for i, q in enumerate(questions)
        ],
    )


@app.post("/submit", response_model=SubmitResponse)
def submit(body: SubmitRequest) -> SubmitResponse:
    """Score the answers server-side and return the full review."""
    session = store.get(body.session_id)
    questions = session.questions

    if len(body.answers) != len(questions):
        raise AppError(f"Expected {len(questions)} answers, got {len(body.answers)}.")
    for a in body.answers:
        if a is not None and not 0 <= a < settings.num_options:
            raise AppError(
                f"Each answer must be null or an option index 0-{settings.num_options - 1}."
            )

    results = [
        QuestionResult(
            id=i,
            question=q.question,
            options=q.options,
            selected_index=selected,
            correct_index=q.correct_index,
            is_correct=selected == q.correct_index,
            explanation=q.explanation,
        )
        for i, (q, selected) in enumerate(zip(questions, body.answers, strict=True))
    ]
    score = sum(r.is_correct for r in results)
    total = len(results)
    return SubmitResponse(
        score=score,
        total=total,
        accuracy=round(score / total * 100, 1),
        results=results,
    )


@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "llm_providers": settings.llm_providers,
        "gemini_key_set": bool(settings.gemini_api_key),
        "groq_key_set": bool(settings.groq_api_key),
    }
