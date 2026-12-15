import { X } from 'lucide-react'
import { Button } from '../../components/Button'
import { FileSummary } from './FileSummary'

interface SelectedFileCardProps {
  file: File
  isRetry: boolean
  onGenerate: () => void
  onRemove: () => void
}

export function SelectedFileCard({ file, isRetry, onGenerate, onRemove }: SelectedFileCardProps) {
  return (
    <div className="rounded-2xl border border-line bg-surface p-6 shadow-panel">
      <div className="flex items-center justify-between gap-4">
        <FileSummary file={file} />
        <Button variant="quiet" onClick={onRemove} aria-label={`Remove ${file.name}`}>
          <X className="size-4" strokeWidth={2} aria-hidden="true" />
          Remove
        </Button>
      </div>
      <div className="mt-6 flex flex-wrap items-center gap-x-5 gap-y-3 border-t border-line pt-6">
        <Button onClick={onGenerate}>{isRetry ? 'Try again' : 'Generate quiz'}</Button>
        <p className="text-sm text-ink-soft">Takes about 15 to 30 seconds.</p>
      </div>
    </div>
  )
}
