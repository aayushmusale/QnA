import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { ApiError, uploadPdf } from '../../api/client'
import type { Quiz } from '../../api/types'
import { UploadScreen } from './UploadScreen'

vi.mock('../../api/client', async (importOriginal) => ({
  ...(await importOriginal<typeof import('../../api/client')>()),
  uploadPdf: vi.fn(),
}))

const uploadPdfMock = vi.mocked(uploadPdf)
const quiz: Quiz = { sessionId: 's1', questions: [] }
const pdf = new File(['%PDF-1.7 body'], 'chapter-3.pdf', { type: 'application/pdf' })

function setup() {
  const onQuizReady = vi.fn()
  const user = userEvent.setup({ applyAccept: false })
  render(<UploadScreen onQuizReady={onQuizReady} />)
  const input = () => document.querySelector<HTMLInputElement>('input[type="file"]')!
  return { user, onQuizReady, input }
}

beforeEach(() => {
  uploadPdfMock.mockReset()
})

describe('UploadScreen', () => {
  it('starts with the drop zone and no generate button', () => {
    setup()
    expect(screen.getByText('Drop your PDF here')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Generate quiz' })).not.toBeInTheDocument()
  })

  it('shows the chosen file with its size and a generate button', async () => {
    const { user, input } = setup()
    await user.upload(input(), pdf)
    expect(screen.getByText('chapter-3.pdf')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Generate quiz' })).toBeInTheDocument()
  })

  it('rejects a non-PDF locally and keeps the drop zone', async () => {
    const { user, input } = setup()
    await user.upload(input(), new File(['x'], 'notes.txt', { type: 'text/plain' }))
    expect(screen.getByRole('alert')).toHaveTextContent(/PDF/)
    expect(screen.getByText('Drop your PDF here')).toBeInTheDocument()
    expect(uploadPdfMock).not.toHaveBeenCalled()
  })

  it('lets the user remove the file and start over', async () => {
    const { user, input } = setup()
    await user.upload(input(), pdf)
    await user.click(screen.getByRole('button', { name: /remove chapter-3\.pdf/i }))
    expect(screen.getByText('Drop your PDF here')).toBeInTheDocument()
  })

  it('uploads and hands the quiz to the parent', async () => {
    uploadPdfMock.mockResolvedValue(quiz)
    const { user, input, onQuizReady } = setup()
    await user.upload(input(), pdf)
    await user.click(screen.getByRole('button', { name: 'Generate quiz' }))
    await waitFor(() => expect(onQuizReady).toHaveBeenCalledWith(quiz))
    expect(uploadPdfMock).toHaveBeenCalledWith(pdf, expect.any(AbortSignal))
  })

  it('shows progress while generating and can be cancelled', async () => {
    uploadPdfMock.mockImplementation(
      (_file, signal) =>
        new Promise((_resolve, reject) =>
          signal?.addEventListener('abort', () => reject(new ApiError('aborted', 'cancelled'))),
        ),
    )
    const { user, input, onQuizReady } = setup()
    await user.upload(input(), pdf)
    await user.click(screen.getByRole('button', { name: 'Generate quiz' }))

    expect(await screen.findByText('Reading your PDF')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Cancel' }))

    expect(await screen.findByRole('button', { name: 'Generate quiz' })).toBeInTheDocument()
    expect(onQuizReady).not.toHaveBeenCalled()
  })

  it('keeps the file and offers a retry after a server error', async () => {
    uploadPdfMock.mockRejectedValueOnce(new ApiError('http', 'The quiz generator is busy.', 503))
    uploadPdfMock.mockResolvedValueOnce(quiz)
    const { user, input, onQuizReady } = setup()
    await user.upload(input(), pdf)
    await user.click(screen.getByRole('button', { name: 'Generate quiz' }))

    expect(await screen.findByRole('alert')).toHaveTextContent('The quiz generator is busy.')
    expect(screen.getByText('chapter-3.pdf')).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: 'Try again' }))
    await waitFor(() => expect(onQuizReady).toHaveBeenCalledWith(quiz))
  })
})
