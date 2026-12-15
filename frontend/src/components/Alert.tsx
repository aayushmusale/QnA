import { CircleAlert } from 'lucide-react'
import type { ReactNode } from 'react'

interface AlertProps {
  children: ReactNode
}

/** Inline error message. Announced immediately to screen readers. */
export function Alert({ children }: AlertProps) {
  return (
    <div
      role="alert"
      className="flex items-start gap-3 rounded-lg border border-danger-line bg-danger-surface px-4 py-3 text-danger-ink"
    >
      <CircleAlert className="mt-0.5 size-5 shrink-0" strokeWidth={1.75} aria-hidden="true" />
      <p>{children}</p>
    </div>
  )
}
