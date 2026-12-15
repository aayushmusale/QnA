import { ArrowLeft, ArrowRight } from 'lucide-react'
import type { Quiz, QuizResult } from '../../api/types'
import { Alert } from '../../components/Alert'
import { Button } from '../../components/Button'
import { OptionList } from './OptionList'
import { QuestionNav } from './QuestionNav'
import { useQuizAttempt } from './useQuizAttempt'

interface QuizScreenProps {
  quiz: Quiz
  onResult: (result: QuizResult) => void
}

export function QuizScreen({ quiz, onResult }: QuizScreenProps) {
  const { answers, current, status, error, answeredCount, total, select, goTo, submit } =
    useQuizAttempt(quiz, onResult)

  const question = quiz.questions[current]
  if (!question) return null

  const isLast = current === total - 1
  const isSubmitting = status === 'submitting'
  const unanswered = total - answeredCount

  return (
    <section aria-labelledby="question-title">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <p className="text-ink-soft">
          Question {current + 1} of {total}
        </p>
        <QuestionNav answers={answers} current={current} onSelect={goTo} />
      </div>

      <h1
        id="question-title"
        key={question.id}
        className="mt-8 max-w-[40ch] text-2xl leading-snug font-bold tracking-tight text-balance"
      >
        {question.question}
      </h1>

      <div className="mt-8">
        <OptionList
          key={question.id}
          name={`question-${question.id}`}
          legend={question.question}
          options={question.options}
          selected={answers[current] ?? null}
          onSelect={(optionIndex) => select(current, optionIndex)}
        />
      </div>

      {error && (
        <div className="mt-6">
          <Alert>{error}</Alert>
        </div>
      )}

      <div className="mt-10 flex flex-wrap items-center justify-between gap-4">
        <Button
          variant="quiet"
          onClick={() => goTo(current - 1)}
          disabled={current === 0 || isSubmitting}
        >
          <ArrowLeft className="size-4" strokeWidth={2} aria-hidden="true" />
          Previous
        </Button>

        {isLast ? (
          <div className="flex items-center gap-4">
            {unanswered > 0 && <p className="text-sm text-ink-soft">{unanswered} unanswered</p>}
            <Button onClick={submit} disabled={isSubmitting}>
              {isSubmitting ? 'Scoring…' : status === 'error' ? 'Try again' : 'Submit answers'}
            </Button>
          </div>
        ) : (
          <Button onClick={() => goTo(current + 1)}>
            Next
            <ArrowRight className="size-4" strokeWidth={2} aria-hidden="true" />
          </Button>
        )}
      </div>
    </section>
  )
}
