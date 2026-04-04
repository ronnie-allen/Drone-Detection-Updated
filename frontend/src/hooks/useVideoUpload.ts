import { useState, useCallback } from 'react'
import { ProcessResponse, UploadState } from '../types'

const API_BASE = import.meta.env.VITE_API_URL || ''

export function useVideoUpload() {
  const [state, setState] = useState<UploadState>('idle')
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<ProcessResponse | null>(null)
  const [jobId, setJobId] = useState<string | null>(null)

  const upload = useCallback(async (file: File) => {
    setState('uploading')
    setError(null)
    setResult(null)

    const formData = new FormData()
    formData.append('video', file)

    try {
      const controller = new AbortController()
      const timeoutId = setTimeout(() => controller.abort(), 30 * 60 * 1000)

      const response = await fetch(`${API_BASE}/api/upload`, {
        method: 'POST',
        body: formData,
        signal: controller.signal,
      })

      clearTimeout(timeoutId)

      if (!response.ok) {
        const errData = await response.json().catch(() => ({ error: 'Upload failed' }))
        throw new Error(errData.error || `HTTP ${response.status}`)
      }

      const data: ProcessResponse = await response.json()
      setJobId(data.job_id)
      setResult(data)
      setState('done')
      return data
    } catch (err: unknown) {
      const message = err instanceof Error
        ? err.name === 'AbortError'
          ? 'Processing timeout. Try a shorter video.'
          : err.message
        : 'Unknown error occurred'

      setError(message)
      setState('error')
      throw err
    }
  }, [])

  const reset = useCallback(() => {
    setState('idle')
    setError(null)
    setResult(null)
    setJobId(null)
  }, [])

  return { state, error, result, jobId, upload, reset }
}
