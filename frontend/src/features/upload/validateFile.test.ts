import { describe, expect, it } from 'vitest'
import { MAX_UPLOAD_BYTES } from '../../config'
import { validatePdf } from './validateFile'

function fileOf(name: string, type: string, size: number): File {
  const file = new File(['x'], name, { type })
  Object.defineProperty(file, 'size', { value: size })
  return file
}

describe('validatePdf', () => {
  it('accepts a PDF by MIME type or by extension', () => {
    expect(validatePdf(fileOf('a.pdf', 'application/pdf', 1000))).toBeNull()
    expect(validatePdf(fileOf('B.PDF', '', 1000))).toBeNull()
  })

  it('rejects other file types', () => {
    expect(validatePdf(fileOf('notes.docx', 'application/msword', 1000))).toMatch(/PDF/)
  })

  it('rejects empty files', () => {
    expect(validatePdf(fileOf('a.pdf', 'application/pdf', 0))).toMatch(/empty/)
  })

  it('rejects files over the limit and names the size', () => {
    const message = validatePdf(fileOf('big.pdf', 'application/pdf', MAX_UPLOAD_BYTES + 1))
    expect(message).toMatch(/big\.pdf/)
    expect(message).toMatch(/10 MB/)
  })

  it('accepts a file exactly at the limit', () => {
    expect(validatePdf(fileOf('edge.pdf', 'application/pdf', MAX_UPLOAD_BYTES))).toBeNull()
  })
})
