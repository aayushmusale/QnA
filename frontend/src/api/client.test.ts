import { afterEach, describe, expect, it, vi } from 'vitest'
import { ApiError, submitAnswers, uploadPdf } from './client'

const pdf = new File(['%PDF-1.7'], 'notes.pdf', { type: 'application/pdf' })

function mockFetch(response: Response | Error | DOMException) {
  const fetchMock = vi.fn(async () => {
    if (!(response instanceof Response)) throw response
    return response
  })
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

afterEach(() => vi.unstubAllGlobals())

describe('uploadPdf', () => {
  it('posts the file as multipart form data and maps the response', async () => {
    const fetchMock = mockFetch(
      json({
        session_id: 'abc',
        questions: [{ id: 0, question: 'Q?', options: ['a', 'b', 'c', 'd'] }],
      }),
    )

    const quiz = await uploadPdf(pdf)

    expect(quiz).toEqual({
      sessionId: 'abc',
      questions: [{ id: 0, question: 'Q?', options: ['a', 'b', 'c', 'd'] }],
    })
    const [url, init] = fetchMock.mock.calls[0] as unknown as [string, RequestInit]
    expect(url).toBe('/api/upload')
    expect(init.method).toBe('POST')
    expect((init.body as FormData).get('file')).toBe(pdf)
  })

  it('surfaces the backend message for a rejected file', async () => {
    mockFetch(json({ detail: 'Password-protected PDFs are not supported.' }, 400))
    await expect(uploadPdf(pdf)).rejects.toMatchObject({
      kind: 'http',
      status: 400,
      message: 'Password-protected PDFs are not supported.',
    })
  })

  it('falls back to a friendly message when the body has no usable detail', async () => {
    mockFetch(json({ detail: [{ loc: ['body'], msg: 'bad' }] }, 413))
    await expect(uploadPdf(pdf)).rejects.toMatchObject({ message: expect.stringMatching(/10 MB/) })

    mockFetch(new Response('<html>oops</html>', { status: 500 }))
    await expect(uploadPdf(pdf)).rejects.toMatchObject({
      message: expect.stringMatching(/try again/i),
    })
  })

  it('reports an unreachable server as a network error', async () => {
    mockFetch(new TypeError('Failed to fetch'))
    await expect(uploadPdf(pdf)).rejects.toMatchObject({ kind: 'network' })
  })

  it('reports a cancelled request as aborted, not as a failure', async () => {
    const controller = new AbortController()
    controller.abort()
    mockFetch(new DOMException('aborted', 'AbortError'))
    const error = await uploadPdf(pdf, controller.signal).catch((e: unknown) => e)
    expect(error).toBeInstanceOf(ApiError)
    expect(error).toMatchObject({ kind: 'aborted' })
  })
})

describe('submitAnswers', () => {
  it('sends snake_case and maps the review back to camelCase', async () => {
    const fetchMock = mockFetch(
      json({
        score: 1,
        total: 1,
        accuracy: 100,
        results: [
          {
            id: 0,
            question: 'Q?',
            options: ['a', 'b', 'c', 'd'],
            selected_index: 2,
            correct_index: 2,
            is_correct: true,
            explanation: 'Because.',
          },
        ],
      }),
    )

    const result = await submitAnswers('abc', [2])

    const [, init] = fetchMock.mock.calls[0] as unknown as [string, RequestInit]
    expect(JSON.parse(init.body as string)).toEqual({ session_id: 'abc', answers: [2] })
    expect(result.results[0]).toMatchObject({ selectedIndex: 2, correctIndex: 2, isCorrect: true })
  })
})
