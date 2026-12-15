import { useEffect, useState } from 'react'

const TICK_MS = 250

/** Milliseconds since the calling component mounted, updated four times a second. */
export function useElapsed(): number {
  const [elapsed, setElapsed] = useState(0)

  useEffect(() => {
    const startedAt = Date.now()
    const id = window.setInterval(() => setElapsed(Date.now() - startedAt), TICK_MS)
    return () => window.clearInterval(id)
  }, [])

  return elapsed
}
