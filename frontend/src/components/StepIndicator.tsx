import { Check } from 'lucide-react'
import { cx } from '../lib/cx'
import { STEPS, type Step } from './steps'

interface StepIndicatorProps {
  current: Step
}

/** Shows where the learner is in the flow. Informational only, not a set of links. */
export function StepIndicator({ current }: StepIndicatorProps) {
  const currentIndex = STEPS.indexOf(current)

  return (
    <nav aria-label="Progress">
      <ol className="flex items-center gap-2 text-sm sm:gap-3">
        {STEPS.map((step, index) => {
          const isCurrent = index === currentIndex
          const isDone = index < currentIndex

          return (
            <li
              key={step}
              aria-current={isCurrent ? 'step' : undefined}
              className={cx(
                'flex items-center gap-1.5',
                isCurrent ? 'font-semibold text-ink' : 'text-ink-faint',
                !isCurrent && 'max-sm:hidden',
              )}
            >
              {isDone && <Check className="size-4" strokeWidth={2} aria-hidden="true" />}
              <span className={cx(isCurrent && 'marker')}>{step}</span>
              {isDone && <span className="sr-only">(done)</span>}
              {index < STEPS.length - 1 && (
                <span
                  aria-hidden="true"
                  className="ml-1 h-px w-5 bg-line-strong max-sm:hidden sm:ml-2"
                />
              )}
            </li>
          )
        })}
      </ol>
    </nav>
  )
}
