import { API_BASE, REQUEST_TIMEOUT_MS } from '../config'
import type { Answers, Quiz, QuizResult } from './types'

export type ApiErrorKind = 'network' | 'timeout' | 'aborted' | 'http'

export class ApiError extends Error {
  readonly kind: ApiErrorKind
  readonly status: number | null

  constructor(kind: ApiErrorKind, message: string, status: number | null = null) {
    super(message)
    this.name = 'ApiError'
    this.kind = kind
    this.status = status
  }
}

/** Response shapes as the FastAPI backend sends them (snake_case). */
interface UploadDto {
  session_id: string
  questions: Quiz['questions']
}

interface SubmitDto {
  score: number
  total: number
  accuracy: number
  results: Array<{
    id: number
    question: string
    options: string[]
    selected_index: number | null
    correct_index: number
    is_correct: boolean
    explanation: string
  }>
}

const FALLBACK_MESSAGES: Record<number, string> = {
  404: 'Your quiz session has expired. Upload your PDF again.',
  413: 'That file is larger than 10 MB. Choose a smaller PDF.',
  415: 'Only PDF files are supported.',
  503: 'The quiz generator is busy right now. Try again in a minute.',
}
const GENERIC_MESSAGE = 'Something went wrong on our side. Please try again.'

/** Prefer the backend's own message (it is written for end users); fall back by status. */
async function readErrorMessage(response: Response): Promise<string> {
  try {
    const body: unknown = await response.json()
    if (typeof body === 'object' && body !== null && 'detail' in body) {
      const { detail } = body
      if (typeof detail === 'string' && detail.trim()) return detail
    }
  } catch {
    // Body was not JSON; use the fallback below.
  }
  return FALLBACK_MESSAGES[response.status] ?? GENERIC_MESSAGE
}

async function request<T>(path: string, init: RequestInit, signal?: AbortSignal): Promise<T> {
  const timeout = AbortSignal.timeout(REQUEST_TIMEOUT_MS)
  const combined = signal ? AbortSignal.any([signal, timeout]) : timeout

  let response: Response
  try {
    response = await fetch(`${API_BASE}${path}`, { ...init, signal: combined })
  } catch {
    if (signal?.aborted) throw new ApiError('aborted', 'Request cancelled.')
    if (timeout.aborted) {
      throw new ApiError('timeout', 'This is taking too long. Please try again.')
    }
    throw new ApiError(
      'network',
      'Could not reach the server. Check that the backend is running, then try again.',
      null,
    )
  }

  if (!response.ok) {
    throw new ApiError('http', await readErrorMessage(response), response.status)
  }
  return (await response.json()) as T
}

/** Uploads a PDF and returns the generated quiz. Answers stay on the server until submit. */
export async function uploadPdf(file: File, signal?: AbortSignal): Promise<Quiz> {
  const body = new FormData()
  body.append('file', file)
  const data = await request<UploadDto>('/upload', { method: 'POST', body }, signal)
  return { sessionId: data.session_id, questions: data.questions }
}

/** Scores the answers on the server and returns the full review. */
export async function submitAnswers(
  sessionId: string,
  answers: Answers,
  signal?: AbortSignal,
): Promise<QuizResult> {
  const data = await request<SubmitDto>(
    '/submit',
    {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ session_id: sessionId, answers }),
    },
    signal,
  )
  return {
    score: data.score,
    total: data.total,
    accuracy: data.accuracy,
    results: data.results.map((item) => ({
      id: item.id,
      question: item.question,
      options: item.options,
      selectedIndex: item.selected_index,
      correctIndex: item.correct_index,
      isCorrect: item.is_correct,
      explanation: item.explanation,
    })),
  }
}
