import { useState } from 'react'
import type { Quiz, QuizResult } from './api/types'
import { AppShell } from './components/AppShell'
import { QuizScreen } from './features/quiz/QuizScreen'
import { ResultsScreen } from './features/results/ResultsScreen'
import { UploadScreen } from './features/upload/UploadScreen'

/** The whole flow is one linear state; there is no routing and nothing survives a refresh. */
type Screen =
  { name: 'upload' } | { name: 'quiz'; quiz: Quiz } | { name: 'results'; result: QuizResult }

export function App() {
  const [screen, setScreen] = useState<Screen>({ name: 'upload' })
  const startOver = () => setScreen({ name: 'upload' })

  switch (screen.name) {
    case 'quiz':
      return (
        <AppShell step="Quiz">
          <QuizScreen
            quiz={screen.quiz}
            onResult={(result) => setScreen({ name: 'results', result })}
          />
        </AppShell>
      )
    case 'results':
      return (
        <AppShell step="Results">
          <ResultsScreen result={screen.result} onStartOver={startOver} />
        </AppShell>
      )
    default:
      return (
        <AppShell step="Upload">
          <UploadScreen onQuizReady={(quiz) => setScreen({ name: 'quiz', quiz })} />
        </AppShell>
      )
  }
}
