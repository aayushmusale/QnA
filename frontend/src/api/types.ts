export interface QuizQuestion {
  id: number
  question: string
  options: string[]
}

export interface Quiz {
  sessionId: string
  questions: QuizQuestion[]
}

/** One entry per question, in order. `null` means the question was left unanswered. */
export type Answers = Array<number | null>

export interface QuestionResult {
  id: number
  question: string
  options: string[]
  selectedIndex: number | null
  correctIndex: number
  isCorrect: boolean
  explanation: string
}

export interface QuizResult {
  score: number
  total: number
  /** Percentage from 0 to 100, one decimal. */
  accuracy: number
  results: QuestionResult[]
}
