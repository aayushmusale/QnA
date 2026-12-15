import { FileUp } from 'lucide-react'
import { useState, type DragEvent } from 'react'
import { cx } from '../../lib/cx'

interface DropZoneProps {
  onFile: (file: File) => void
}

/** Drag-and-drop target built on a native file input, so keyboard and screen readers work. */
export function DropZone({ onFile }: DropZoneProps) {
  const [isDragging, setIsDragging] = useState(false)

  const handleDragOver = (event: DragEvent<HTMLLabelElement>) => {
    event.preventDefault()
    setIsDragging(true)
  }

  const handleDragLeave = (event: DragEvent<HTMLLabelElement>) => {
    // dragleave also fires when crossing into a child element; ignore that.
    if (!event.currentTarget.contains(event.relatedTarget as Node | null)) setIsDragging(false)
  }

  const handleDrop = (event: DragEvent<HTMLLabelElement>) => {
    event.preventDefault()
    setIsDragging(false)
    const file = event.dataTransfer.files[0]
    if (file) onFile(file)
  }

  return (
    <label
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
      className={cx(
        'flex cursor-pointer flex-col items-center rounded-2xl border-2 border-dashed px-6 py-14 text-center',
        'transition-colors duration-150 has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-offset-4 has-[:focus-visible]:outline-accent',
        isDragging
          ? 'border-accent bg-accent/5'
          : 'border-line-strong bg-surface hover:border-accent hover:bg-accent/[0.03]',
      )}
    >
      <input
        type="file"
        accept="application/pdf,.pdf"
        className="sr-only"
        onChange={(event) => {
          const file = event.target.files?.[0]
          if (file) onFile(file)
          event.target.value = ''
        }}
      />
      <FileUp className="size-8 text-ink-soft" strokeWidth={1.5} aria-hidden="true" />
      <span className="mt-4 text-xl font-semibold">
        {isDragging ? 'Release to add your PDF' : 'Drop your PDF here'}
      </span>
      <span className="mt-1 text-ink-soft">
        or{' '}
        <span className="font-semibold text-accent underline underline-offset-4">
          choose a file
        </span>
      </span>
      <span className="mt-6 text-sm text-ink-soft">
        PDF, up to 10 MB. Scanned pages without selectable text won’t work.
      </span>
    </label>
  )
}
