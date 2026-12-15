import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import type { QuizResult } from '../../api/types'
import { ResultsScreen } from './ResultsScreen'

const RESULT: QuizResult = {
  score: 1,
  total: 2,
  accuracy: 50,
  results: [
    {
      id: 1,
      question: 'Right one?',
      options: ['yes', 'no', 'maybe', 'never'],
      selectedIndex: 0,
      correctIndex: 0,
      isCorrect: true,
      explanation: 'Because yes.',
    },
    {
      id: 2,
      question: 'Wrong one?',
      options: ['w1', 'w2', 'w3', 'w4'],
      selectedIndex: 1,
      correctIndex: 2,
      isCorrect: false,
      explanation: 'Because w3.',
    },
  ],
}

describe('ResultsScreen', () => {
  it('shows score, accuracy and per-question explanations', () => {
    render(<ResultsScreen result={RESULT} onStartOver={vi.fn()} />)

    expect(screen.getByText('1/2')).toBeInTheDocument()
    expect(screen.getByText('50% accuracy')).toBeInTheDocument()
    expect(screen.getByText('Because yes.')).toBeInTheDocument()
    expect(screen.getByText('Because w3.')).toBeInTheDocument()
  })

  it('labels the picked wrong answer and the correct answer with text, not colour alone', () => {
    render(<ResultsScreen result={RESULT} onStartOver={vi.fn()} />)

    expect(screen.getByText('Your answer')).toBeInTheDocument()
    expect(screen.getAllByText('Correct answer')).toHaveLength(2)
    expect(screen.getByText('Incorrect')).toBeInTheDocument()
  })
})
