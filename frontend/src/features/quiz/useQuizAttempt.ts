import { useCallback, useEffect, useRef, useState } from 'react'
import { ApiError, submitAnswers } from '../../api/client'
import type { Answers, Quiz, QuizResult } from '../../api/types'

export type AttemptStatus = 'answering' | 'submitting' | 'error'

function messageFor(error: unknown): string {
  if (error instanceof ApiError) return error.message
  return 'Something went wrong. Please try again.'
}

/** Drives the quiz screen: current question, picked answers and the submit request. */
export function useQuizAttempt(quiz: Quiz, onResult: (result: QuizResult) => void) {
  const total = quiz.questions.length
  const [answers, setAnswers] = useState<Answers>(() => Array<number | null>(total).fill(null))
  const [current, setCurrent] = useState(0)
  const [status, setStatus] = useState<AttemptStatus>('answering')
  const [error, setError] = useState<string | null>(null)
  const controllerRef = useRef<AbortController | null>(null)

  useEffect(() => () => controllerRef.current?.abort(), [])

  const select = useCallback((questionIndex: number, optionIndex: number) => {
    setAnswers((previous) =>
      previous.map((value, i) => (i === questionIndex ? optionIndex : value)),
    )
  }, [])

  const goTo = useCallback(
    (index: number) => setCurrent(Math.min(Math.max(index, 0), total - 1)),
    [total],
  )

  const submit = useCallback(async () => {
    if (status === 'submitting') return

    const controller = new AbortController()
    controllerRef.current = controller
    setStatus('submitting')
    setError(null)

    try {
      onResult(await submitAnswers(quiz.sessionId, answers, controller.signal))
    } catch (caught) {
      if (caught instanceof ApiError && caught.kind === 'aborted') return
      setStatus('error')
      setError(messageFor(caught))
    }
  }, [answers, onResult, quiz.sessionId, status])

  const answeredCount = answers.filter((value) => value !== null).length

  return { answers, current, status, error, answeredCount, total, select, goTo, submit }
}
