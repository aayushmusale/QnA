# Recap — PDF to Quiz

Recap turns a PDF into a five-question multiple-choice quiz using Retrieval-Augmented Generation (RAG). Upload a document, take the test, and get a score with every answer explained and grounded in your own text.

## Features

- **One PDF in, five MCQs out.** Each question has four options and exactly one correct answer.
- **Diverse questions.** Topic clustering over the document means the five questions cover different parts of it instead of repeating one idea.
- **Grounded in the source.** Every question carries an evidence quote from the document, and the quote is verified before the quiz is shown.
- **Hard-to-guess options.** Options are kept similar in length and style, so the longest option is not a giveaway.
- **Server-side scoring.** Correct answers never reach the browser until the quiz is submitted.
- **Resilient generation.** Gemini is the primary model; Groq takes over automatically if Gemini fails or is slow.
- **Accepts any readable document.** Repetitive or short documents are still processed; the pipeline adapts instead of rejecting them.

## Scope and limits

| Item | Behaviour |
| --- | --- |
| Input | One digitally generated PDF per session (scanned PDFs are not supported) |
| Size | Up to 10 MB, 300 pages |
| Users | No login; one document per session |
| Storage | In-memory sessions with a one-hour expiry; nothing persists across restarts |

## Architecture

```
┌──────────────────────┐        /api (Vite proxy)        ┌─────────────────────────────┐
│  React SPA           │ ──────────────────────────────▶ │  FastAPI                    │
│  Upload → Quiz →     │ ◀────────────────────────────── │  POST /upload  POST /submit │
│  Results             │                                 │  GET  /health               │
└──────────────────────┘                                 └──────────────┬──────────────┘
                                                                        │
                    ┌───────────────────────────────────────────────────┘
                    ▼
   PDF ─▶ parse ─▶ chunk ─▶ embed ─▶ dedupe ─▶ store ─▶ cluster ─▶ LLM ─▶ quality gate ─▶ session
  (PyMuPDF) (LangChain) (MiniLM)  (cosine)  (Chroma)  (KMeans)  (Gemini/Groq)  (validate)   (in-memory)
```

### Backend pipeline

| Stage | Module | What it does |
| --- | --- | --- |
| Parse | `services/pdf_parser.py` | Validates type and size, extracts text with PyMuPDF, rejects corrupted, encrypted or empty files |
| Chunk | `services/chunker.py` | Splits text with a recursive splitter; shrinks the chunk size until there are enough chunks |
| Embed | `services/embedder.py` | Local `all-MiniLM-L6-v2` embeddings, normalised so a dot product is cosine similarity |
| Index | `services/indexer.py`, `vector_store.py` | Drops near-duplicate chunks (cosine ≥ 0.95), stores the rest in an ephemeral ChromaDB collection |
| Select | `services/diversity.py` | KMeans (k=5) groups chunks by topic; each cluster contributes a representative chunk plus its nearest neighbours as context. Falls back to sentence sections for small documents |
| Generate | `services/llm/` | Builds the prompt and asks the LLM for structured JSON; a router fails over between providers |
| Validate | `services/quiz_generator.py` | Checks structure, evidence quote, option-length bias and near-duplicate stems; regenerates failing questions, then shuffles options |
| Session | `services/sessions.py` | Keeps the answer key server-side with a TTL |
| Orchestrate | `services/pipeline.py` | Runs the stages above in order |

### Frontend

A single-page app with a linear state machine (`upload → quiz → results`) and no routing.

| Area | Path | Role |
| --- | --- | --- |
| Upload | `src/features/upload/` | Drag-and-drop, client-side type and size check, staged loading, cancel and retry |
| Quiz | `src/features/quiz/` | One question at a time, question navigation, submit |
| Results | `src/features/results/` | Score, accuracy, per-question review and explanations |
| API client | `src/api/` | Typed `fetch` wrapper with timeout, cancellation and friendly errors |
| Design system | `src/index.css`, `DESIGN.md` | Tailwind v4 tokens and the highlighter-marker motif |

## Tech stack

| Layer | Technology |
| --- | --- |
| Frontend | React 19, Vite, TypeScript (strict), Tailwind CSS v4, lucide-react |
| Frontend tooling | Vitest, Testing Library, oxlint, Prettier |
| Backend | Python 3.13, FastAPI, Pydantic v2, Uvicorn |
| PDF and text | PyMuPDF, LangChain text splitters |
| Embeddings and retrieval | sentence-transformers (`all-MiniLM-L6-v2`), ChromaDB, scikit-learn (KMeans) |
| LLMs | Google Gemini Flash (primary), Groq `gpt-oss-120b` (fallback) |
| Backend tooling | pytest, Ruff |

## Workflow

1. **Upload.** The user drops a PDF. The browser rejects non-PDFs and files over 10 MB before sending anything.
2. **Generate.** The backend parses, chunks, embeds and clusters the document, then asks the LLM for five questions, one per topic cluster. This takes roughly 15 to 30 seconds.
3. **Quality gate.** Questions that fail validation are regenerated. The final options are shuffled and the answer key is stored against a session id.
4. **Quiz.** The browser receives only the questions and options, never the answers.
5. **Submit.** The browser sends the picked options. The server scores them and returns the score, accuracy, correct answers and explanations.
6. **Review.** Correct and incorrect picks are marked with icons and text, not colour alone, and each question shows its explanation.

## API

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/upload` | Multipart PDF upload. Returns `session_id` and the five questions (no answers) |
| `POST` | `/submit` | Body `{ session_id, answers }`. Returns score, accuracy and a per-question review |
| `GET` | `/health` | Liveness and configured providers |

Errors are returned as `{ "detail": "<message>" }` with a user-readable message. Notable codes: `400` unreadable or empty PDF, `404` expired session, `413` file too large, `415` not a PDF, `422` quiz could not be generated, `503` all LLM providers unavailable.

## Getting started

### Prerequisites

- Python 3.13
- Node.js 20 or newer
- A free [Gemini API key](https://aistudio.google.com/) and a free [Groq API key](https://console.groq.com/)

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate            # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
copy .env.example .env            # macOS/Linux: cp .env.example .env
```

Fill in `GEMINI_API_KEY` and `GROQ_API_KEY` in `backend/.env`, then start the server:

```bash
python -m uvicorn app.main:app --port 8000
```

The first request downloads the embedding model (about 90 MB) and caches it locally.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open <http://localhost:5173>. The dev server proxies `/api` to `http://127.0.0.1:8000`.

## Configuration

Set in `backend/.env` (see `.env.example`):

| Variable | Purpose | Default |
| --- | --- | --- |
| `GEMINI_API_KEY` | Primary LLM key | none |
| `GROQ_API_KEY` | Fallback LLM key | none |
| `GEMINI_MODEL` | Gemini model name | `gemini-3.6-flash` |
| `GROQ_MODEL` | Groq model name | `openai/gpt-oss-120b` |
| `LLM_PROVIDERS` | Provider order, first is primary | `gemini,groq` |
| `GROQ_REASONING_EFFORT` | `low`, `medium` or `high` | `low` |
| `FRONTEND_ORIGIN` | Allowed CORS origin | `http://localhost:5173` |

Model names change often on free tiers; check the provider console if a model returns 404. Tunable limits (chunk size, thresholds, TTL) live in `backend/app/config.py`.

## Testing and quality

```bash
# Backend (uses a fake LLM, no network or keys needed)
cd backend
python -m pytest
ruff check . && ruff format --check .

# Frontend
cd frontend
npm run check        # typecheck, lint, tests
npm run build
```

A live smoke test against the real providers is available with `python -m scripts.smoke_llm [gemini|groq]`.

## Project structure

```
DataFortune/
├── backend/
│   ├── app/
│   │   ├── main.py            # FastAPI app and routes
│   │   ├── config.py          # Settings
│   │   ├── schemas.py         # Pydantic models
│   │   ├── errors.py          # Typed application errors
│   │   └── services/          # Pipeline stages and LLM layer
│   ├── scripts/               # Live smoke test
│   └── tests/
├── frontend/
│   └── src/
│       ├── api/               # Client and types
│       ├── components/        # Shared UI
│       ├── features/          # upload, quiz, results
│       ├── hooks/ lib/        # Utilities
│       └── App.tsx            # Screen state machine
├── PRODUCT.md                 # Users, purpose, constraints
└── DESIGN.md                  # Design system
```

## Security notes

- API keys live only in `backend/.env`, which is git-ignored. Never commit it.
- Uploads are validated by magic bytes, size and page count; the PDF is parsed in memory and not written to disk.
- Correct answers stay on the server until the quiz is submitted.

## Known limitations

- Local development only; no deployment configuration yet.
- Sessions are in memory, so a server restart invalidates open quizzes.
- Free-tier LLMs can be slow or rate-limited; failover handles most cases but a request can still take up to about 30 seconds.
- Very short or repetitive documents can yield questions that overlap in topic.
