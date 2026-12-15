import { MAX_UPLOAD_BYTES } from '../../config'
import { formatBytes } from '../../lib/format'

const MAX_MB = MAX_UPLOAD_BYTES / (1024 * 1024)

function looksLikePdf(file: File): boolean {
  return file.type === 'application/pdf' || file.name.toLowerCase().endsWith('.pdf')
}

/**
 * Quick checks before any upload. Returns a user-facing message, or null when the file is fine.
 * The server repeats these checks (and inspects the real file header); this is only for speed.
 */
export function validatePdf(file: File): string | null {
  if (!looksLikePdf(file)) return 'That doesn’t look like a PDF. Choose a file ending in .pdf.'
  if (file.size === 0) return 'That file is empty. Choose a different PDF.'
  if (file.size > MAX_UPLOAD_BYTES) {
    return `“${file.name}” is ${formatBytes(file.size)}. The limit is ${MAX_MB} MB.`
  }
  return null
}
