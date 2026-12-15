const KILOBYTE = 1024
const MEGABYTE = KILOBYTE * 1024

/** Human-readable file size, for example "2.4 MB". */
export function formatBytes(bytes: number): string {
  if (bytes < KILOBYTE) return `${bytes} B`
  if (bytes < MEGABYTE) return `${Math.round(bytes / KILOBYTE)} KB`
  return `${(bytes / MEGABYTE).toFixed(1)} MB`
}
