import type { ReactNode } from 'react'
import { StepIndicator } from './StepIndicator'
import type { Step } from './steps'

interface AppShellProps {
  step: Step
  children: ReactNode
}

export function AppShell({ step, children }: AppShellProps) {
  return (
    <div className="flex min-h-dvh flex-col">
      <header className="border-b border-line bg-shell">
        <div className="mx-auto flex h-16 max-w-3xl items-center justify-between px-6">
          <span className="text-lg font-bold tracking-tight">Recap</span>
          <StepIndicator current={step} />
        </div>
      </header>
      <main className="mx-auto w-full max-w-3xl flex-1 px-6 pt-14 pb-20 sm:pt-20">{children}</main>
    </div>
  )
}
