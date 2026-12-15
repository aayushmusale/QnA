import type { QuizResult } from '../../api/types'

interface ScoreSummaryProps {
  result: QuizResult
}

/** Headline score plus accuracy. The score carries the one marker stroke on this screen. */
export function ScoreSummary({ result }: ScoreSummaryProps) {
  const { score, total, accuracy } = result

  return (
    <div className="rounded-2xl border border-line bg-surface p-6 shadow-panel sm:p-8">
      <h1 className="text-lg font-semibold text-ink-soft">Your result</h1>
      <p className="mt-2 flex flex-wrap items-baseline gap-x-6 gap-y-1">
        <span className="text-6xl font-bold tracking-tight">
          <span className="marker marker-swipe">
            {score}/{total}
          </span>
        </span>
        <span className="text-xl text-ink-soft">{accuracy}% accuracy</span>
      </p>
    </div>
  )
}
