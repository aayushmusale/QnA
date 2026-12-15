import type { QuizResult } from '../../api/types'
import { Button } from '../../components/Button'
import { ReviewItem } from './ReviewItem'
import { ScoreSummary } from './ScoreSummary'

interface ResultsScreenProps {
  result: QuizResult
  onStartOver: () => void
}

export function ResultsScreen({ result, onStartOver }: ResultsScreenProps) {
  return (
    <section aria-label="Quiz results">
      <ScoreSummary result={result} />

      <h2 className="mt-12 text-2xl font-bold tracking-tight">Review</h2>
      <ol className="mt-6 space-y-6">
        {result.results.map((item, index) => (
          <ReviewItem key={item.id} number={index + 1} result={item} />
        ))}
      </ol>

      <Button className="mt-10" onClick={onStartOver}>
        Try another PDF
      </Button>
    </section>
  )
}
