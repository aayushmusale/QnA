import { FileText } from 'lucide-react'
import { formatBytes } from '../../lib/format'

interface FileSummaryProps {
  file: File
}

/** File name and size, shared by the "ready" and "generating" cards. */
export function FileSummary({ file }: FileSummaryProps) {
  return (
    <div className="flex min-w-0 items-center gap-4">
      <FileText className="size-8 shrink-0 text-accent" strokeWidth={1.5} aria-hidden="true" />
      <div className="min-w-0">
        <p className="truncate font-semibold" title={file.name}>
          {file.name}
        </p>
        <p className="text-sm text-ink-soft">{formatBytes(file.size)}</p>
      </div>
    </div>
  )
}
