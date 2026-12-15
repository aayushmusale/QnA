/** Base path for API calls. In development the Vite dev server proxies it to FastAPI. */
export const API_BASE = import.meta.env.VITE_API_BASE ?? '/api'

/** Mirrors the backend limit (`max_upload_bytes`); the server remains the real enforcement. */
export const MAX_UPLOAD_BYTES = 10 * 1024 * 1024

/** Generation normally takes 15-30 s; this only bounds a stuck request. */
export const REQUEST_TIMEOUT_MS = 120_000
