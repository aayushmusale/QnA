import { Check } from 'lucide-react'
import { Button } from '../../components/Button'
import { useElapsed } from '../../hooks/useElapsed'
import { cx } from '../../lib/cx'
import { FileSummary } from './FileSummary'
import { GENERATION_STAGES, SLOW_AFTER_MS, stageIndexAt } from './stages'

interface GeneratingPanelProps {
  file: File
  onCancel: () => void
}

export function GeneratingPanel({ file, onCancel }: GeneratingPanelProps) {
  const elapsed = useElapsed()
  const currentIndex = stageIndexAt(elapsed)
  const isSlow = elapsed >= SLOW_AFTER_MS

  return (
    <div className="overflow-hidden rounded-2xl border border-line bg-surface shadow-panel">
      <div
        className="progress-indeterminate h-0.5 w-full overflow-hidden bg-line"
        aria-hidden="true"
      />
      <div className="p-6">
        <FileSummary file={file} />

        <ol className="mt-6 space-y-3 border-t border-line pt-6">
          {GENERATION_STAGES.map((stage, index) => {
            const isCurrent = index === currentIndex
            const isDone = index < currentIndex

            return (
              <li
                key={stage.label}
                aria-current={isCurrent ? 'step' : undefined}
                className={cx(
                  'flex items-center gap-3',
                  isCurrent
                    ? 'font-semibold text-ink'
                    : isDone
                      ? 'text-ink-soft'
                      : 'text-ink-faint',
                )}
              >
                <span className="grid size-5 shrink-0 place-items-center" aria-hidden="true">
                  {isDone ? (
                    <Check className="size-4 text-accent" strokeWidth={2.25} />
                  ) : (
                    <span
                      className={cx(
                        'size-1.5 rounded-full',
                        isCurrent ? 'bg-accent' : 'bg-line-strong',
                      )}
                    />
                  )}
                </span>
                <span
                  key={isCurrent ? 'now' : 'idle'}
                  className={cx(isCurrent && 'marker marker-swipe')}
                >
                  {stage.label}
                </span>
              </li>
            )
          })}
        </ol>

        <div className="mt-6 flex flex-wrap items-center justify-between gap-x-5 gap-y-3 border-t border-line pt-6">
          <p className="text-sm text-ink-soft" role="status">
            {isSlow
              ? 'Still working. Long or dense documents can take a little longer.'
              : 'Usually takes 15 to 30 seconds.'}
          </p>
          <Button variant="quiet" className="ml-auto" onClick={onCancel}>
            Cancel
          </Button>
        </div>
      </div>
    </div>
  )
}
