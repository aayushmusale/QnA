import { cx } from '../../lib/cx'
import type { Answers } from '../../api/types'

interface QuestionNavProps {
  answers: Answers
  current: number
  onSelect: (index: number) => void
}

/** Numbered chips: current is filled, answered are outlined strongly, unanswered are faint. */
export function QuestionNav({ answers, current, onSelect }: QuestionNavProps) {
  return (
    <nav aria-label="Questions">
      <ol className="flex items-center gap-2">
        {answers.map((answer, index) => {
          const isCurrent = index === current
          const state = answer === null ? 'unanswered' : 'answered'

          return (
            <li key={index}>
              <button
                type="button"
                onClick={() => onSelect(index)}
                aria-current={isCurrent ? 'step' : undefined}
                aria-label={`Question ${index + 1}, ${state}`}
                className={cx(
                  'size-9 rounded-full border text-sm font-semibold transition-colors duration-150',
                  isCurrent && 'border-accent bg-accent text-white',
                  !isCurrent && answer !== null && 'border-accent text-accent hover:bg-accent/10',
                  !isCurrent &&
                    answer === null &&
                    'border-line-strong text-ink-faint hover:bg-ink/5',
                )}
              >
                {index + 1}
              </button>
            </li>
          )
        })}
      </ol>
    </nav>
  )
}
