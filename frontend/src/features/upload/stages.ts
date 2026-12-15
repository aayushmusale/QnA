/**
 * Labels shown while the quiz is generated. The backend is a single request and reports no
 * progress, so these advance on a timer that approximates the real pipeline. They never show
 * percentages, and the last stage stays on screen until the response arrives.
 */
export interface GenerationStage {
  label: string
  startsAtMs: number
}

export const GENERATION_STAGES: readonly GenerationStage[] = [
  { label: 'Reading your PDF', startsAtMs: 0 },
  { label: 'Finding the main topics', startsAtMs: 4_000 },
  { label: 'Writing questions', startsAtMs: 9_000 },
  { label: 'Checking each answer against your text', startsAtMs: 17_000 },
]

/** After this long, tell the user the wait is longer than usual. */
export const SLOW_AFTER_MS = 35_000

export function stageIndexAt(elapsedMs: number): number {
  let current = 0
  GENERATION_STAGES.forEach((stage, index) => {
    if (elapsedMs >= stage.startsAtMs) current = index
  })
  return current
}
