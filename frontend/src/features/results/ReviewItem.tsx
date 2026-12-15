import { Check, X } from 'lucide-react'
import type { CSSProperties } from 'react'
import type { QuestionResult } from '../../api/types'
import { cx } from '../../lib/cx'
import { optionLabel } from '../../lib/options'

interface ReviewItemProps {
  number: number
  result: QuestionResult
}

type Verdict = 'correct' | 'wrong' | 'neutral'

function verdictFor(result: QuestionResult, index: number): Verdict {
  if (index === result.correctIndex) return 'correct'
  if (index === result.selectedIndex) return 'wrong'
  return 'neutral'
}

const MARKER_COLOR: Record<Exclude<Verdict, 'neutral'>, string> = {
  correct: 'var(--color-marker-correct)',
  wrong: 'var(--color-marker-wrong)',
}

/** One reviewed question. Colour is paired with an icon and a text tag, never colour alone. */
export function ReviewItem({ number, result }: ReviewItemProps) {
  const { question, options, selectedIndex, isCorrect, explanation } = result

  return (
    <li className="rounded-2xl border border-line bg-surface p-6 shadow-panel">
      <h3 className="flex items-start gap-3 text-lg leading-snug font-bold">
        <span className="text-ink-faint">{number}.</span>
        <span>{question}</span>
      </h3>
      <p className="mt-1 pl-8 text-sm font-semibold text-ink-soft">
        {selectedIndex === null ? 'Not answered' : isCorrect ? 'Correct' : 'Incorrect'}
      </p>

      <ul className="mt-5 space-y-2">
        {options.map((option, index) => {
          const verdict = verdictFor(result, index)
          const tag =
            verdict === 'correct' ? 'Correct answer' : verdict === 'wrong' ? 'Your answer' : null

          return (
            <li
              key={option}
              className={cx(
                'flex items-start gap-3 rounded-lg border px-3 py-2.5',
                verdict === 'neutral' ? 'border-line text-ink-soft' : 'border-line-strong',
              )}
            >
              <span className="mt-0.5 flex size-6 shrink-0 items-center justify-center text-sm font-semibold">
                {verdict === 'correct' && (
                  <Check className="size-5" strokeWidth={2.5} aria-hidden="true" />
                )}
                {verdict === 'wrong' && (
                  <X className="size-5" strokeWidth={2.5} aria-hidden="true" />
                )}
                {verdict === 'neutral' && optionLabel(index)}
              </span>
              <span className="flex-1">
                <span
                  className={cx(verdict !== 'neutral' && 'marker')}
                  style={
                    verdict !== 'neutral'
                      ? ({ '--marker-color': MARKER_COLOR[verdict] } as CSSProperties)
                      : undefined
                  }
                >
                  {option}
                </span>
              </span>
              {tag && <span className="shrink-0 text-sm font-semibold">{tag}</span>}
            </li>
          )
        })}
      </ul>

      <p className="mt-5 text-ink-soft">
        <span className="font-semibold text-ink">Why: </span>
        {explanation}
      </p>
    </li>
  )
}
