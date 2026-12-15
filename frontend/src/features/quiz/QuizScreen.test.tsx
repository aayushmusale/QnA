import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import * as client from '../../api/client'
import type { Quiz, QuizResult } from '../../api/types'
import { QuizScreen } from './QuizScreen'

const QUIZ: Quiz = {
  sessionId: 'abc',
  questions: [
    { id: 1, question: 'First question?', options: ['a1', 'a2', 'a3', 'a4'] },
    { id: 2, question: 'Second question?', options: ['b1', 'b2', 'b3', 'b4'] },
  ],
}

const RESULT: QuizResult = { score: 1, total: 2, accuracy: 50, results: [] }

describe('QuizScreen', () => {
  beforeEach(() => {
    vi.restoreAllMocks()
  })

  it('walks through questions and submits the picked answers', async () => {
    const submit = vi.spyOn(client, 'submitAnswers').mockResolvedValue(RESULT)
    const onResult = vi.fn()
    const user = userEvent.setup()
    render(<QuizScreen quiz={QUIZ} onResult={onResult} />)

    await user.click(screen.getByLabelText(/a2/))
    await user.click(screen.getByRole('button', { name: /next/i }))
    expect(screen.getByRole('heading', { name: 'Second question?' })).toBeInTheDocument()
    expect(screen.getByText('1 unanswered')).toBeInTheDocument()

    await user.click(screen.getByLabelText(/b4/))
    await user.click(screen.getByRole('button', { name: /submit answers/i }))

    expect(submit).toHaveBeenCalledWith('abc', [1, 3], expect.any(AbortSignal))
    expect(onResult).toHaveBeenCalledWith(RESULT)
  })

  it('sends null for unanswered questions', async () => {
    const submit = vi.spyOn(client, 'submitAnswers').mockResolvedValue(RESULT)
    const user = userEvent.setup()
    render(<QuizScreen quiz={QUIZ} onResult={vi.fn()} />)

    await user.click(screen.getByRole('button', { name: /question 2/i }))
    await user.click(screen.getByRole('button', { name: /submit answers/i }))

    expect(submit).toHaveBeenCalledWith('abc', [null, null], expect.any(AbortSignal))
  })

  it('shows the server error and allows retrying', async () => {
    vi.spyOn(client, 'submitAnswers').mockRejectedValue(
      new client.ApiError('http', 'Your quiz session has expired.', 404),
    )
    const user = userEvent.setup()
    render(<QuizScreen quiz={QUIZ} onResult={vi.fn()} />)

    await user.click(screen.getByRole('button', { name: /question 2/i }))
    await user.click(screen.getByRole('button', { name: /submit answers/i }))

    expect(await screen.findByRole('alert')).toHaveTextContent('session has expired')
    expect(screen.getByRole('button', { name: /try again/i })).toBeEnabled()
  })
})
