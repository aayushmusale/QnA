import { useCallback, useEffect, useRef, useState } from 'react'
import { ApiError, uploadPdf } from '../../api/client'
import type { Quiz } from '../../api/types'
import { validatePdf } from './validateFile'

export type UploadStatus = 'idle' | 'selected' | 'generating' | 'error'

export interface UploadState {
  status: UploadStatus
  /** Kept through an error so the user can retry without choosing the file again. */
  file: File | null
  error: string | null
}

const INITIAL_STATE: UploadState = { status: 'idle', file: null, error: null }

function messageFor(error: unknown): string {
  if (error instanceof ApiError) return error.message
  return 'Something went wrong. Please try again.'
}

/** Drives the upload screen: file selection, the generation request, cancel and retry. */
export function useQuizUpload(onQuizReady: (quiz: Quiz) => void) {
  const [state, setState] = useState<UploadState>(INITIAL_STATE)
  const controllerRef = useRef<AbortController | null>(null)

  useEffect(() => () => controllerRef.current?.abort(), [])

  const selectFile = useCallback((file: File) => {
    const problem = validatePdf(file)
    setState(
      problem
        ? { status: 'error', file: null, error: problem }
        : { status: 'selected', file, error: null },
    )
  }, [])

  const clearFile = useCallback(() => setState(INITIAL_STATE), [])

  const cancel = useCallback(() => controllerRef.current?.abort(), [])

  const generate = useCallback(async () => {
    const file = state.file
    if (!file || state.status === 'generating') return

    const controller = new AbortController()
    controllerRef.current = controller
    setState({ status: 'generating', file, error: null })

    try {
      onQuizReady(await uploadPdf(file, controller.signal))
    } catch (error) {
      if (error instanceof ApiError && error.kind === 'aborted') {
        setState({ status: 'selected', file, error: null })
      } else {
        setState({ status: 'error', file, error: messageFor(error) })
      }
    } finally {
      if (controllerRef.current === controller) controllerRef.current = null
    }
  }, [state.file, state.status, onQuizReady])

  return { state, selectFile, clearFile, generate, cancel }
}
