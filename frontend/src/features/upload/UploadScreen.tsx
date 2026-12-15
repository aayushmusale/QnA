import { Alert } from '../../components/Alert'
import type { Quiz } from '../../api/types'
import { DropZone } from './DropZone'
import { GeneratingPanel } from './GeneratingPanel'
import { SelectedFileCard } from './SelectedFileCard'
import { useQuizUpload } from './useQuizUpload'

interface UploadScreenProps {
  onQuizReady: (quiz: Quiz) => void
}

export function UploadScreen({ onQuizReady }: UploadScreenProps) {
  const { state, selectFile, clearFile, generate, cancel } = useQuizUpload(onQuizReady)
  const { status, file, error } = state

  return (
    <section aria-labelledby="upload-title">
      <h1
        id="upload-title"
        className="max-w-[20ch] text-4xl leading-tight font-bold tracking-tight text-balance"
      >
        Turn any PDF into a <span className="marker">five-question quiz</span>
      </h1>
      <p className="mt-5 max-w-[56ch] text-lg text-ink-soft">
        Upload a chapter, paper or set of notes. Every question comes from your document, and after
        you submit you’ll see each answer explained.
      </p>

      <div className="mt-10 space-y-4">
        {status === 'generating' && file ? (
          <GeneratingPanel file={file} onCancel={cancel} />
        ) : file ? (
          <SelectedFileCard
            file={file}
            isRetry={status === 'error'}
            onGenerate={generate}
            onRemove={clearFile}
          />
        ) : (
          <DropZone onFile={selectFile} />
        )}
        {status === 'error' && error && <Alert>{error}</Alert>}
      </div>
    </section>
  )
}
