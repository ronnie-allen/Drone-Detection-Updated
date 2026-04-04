import { useState, useCallback, useEffect, useRef } from 'react'
import { ProcessResponse, UploadState } from '../types'

const API_BASE = import.meta.env.VITE_API_URL || ''

export function useVideoUpload() {
  const [state, setState] = useState<UploadState>('idle')
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<ProcessResponse | null>(null)
  const [jobId, setJobId] = useState<string | null>(null)
  const [uploadProgress, setUploadProgress] = useState(0)
  const isMountedRef = useRef(true)

  useEffect(() => {
    isMountedRef.current = true
    return () => { isMountedRef.current = false }
  }, [])

  const upload = useCallback(async (file: File) => {
    setState('uploading')
    setError(null)
    setResult(null)
    setUploadProgress(0)

    const xhr = new XMLHttpRequest()
    const formData = new FormData()
    formData.append('video', file)

    return new Promise<ProcessResponse>((resolve, reject) => {
      xhr.upload.addEventListener('progress', (e) => {
        if (e.lengthComputable && isMountedRef.current) {
          setUploadProgress(Math.round((e.loaded / e.total) * 100))
        }
      })

      xhr.addEventListener('load', () => {
        if (!isMountedRef.current) return
        if (xhr.status >= 200 && xhr.status < 300) {
          try {
            const data: ProcessResponse = JSON.parse(xhr.responseText)
            setJobId(data.job_id)
            setResult(data)
            setState('done')
            resolve(data)
          } catch {
            setError('Invalid server response')
            setState('error')
            reject(new Error('Invalid server response'))
          }
        } else {
          try {
            const errData = JSON.parse(xhr.responseText)
            const message = errData.detail || `HTTP ${xhr.status}`
            setError(message)
            setState('error')
            reject(new Error(message))
          } catch {
            setError(`HTTP ${xhr.status}`)
            setState('error')
            reject(new Error(`HTTP ${xhr.status}`))
          }
        }
      })

      xhr.addEventListener('error', () => {
        if (!isMountedRef.current) return
        setError('Network error. Check if the server is running.')
        setState('error')
        reject(new Error('Network error'))
      })

      xhr.addEventListener('timeout', () => {
        if (!isMountedRef.current) return
        setError('Processing timeout. Try a shorter video.')
        setState('error')
        reject(new Error('Processing timeout'))
      })

      xhr.open('POST', `${API_BASE}/api/upload`)
      xhr.timeout = 30 * 60 * 1000
      xhr.send(formData)
    })
  }, [])

  const reset = useCallback(() => {
    setState('idle')
    setError(null)
    setResult(null)
    setJobId(null)
    setUploadProgress(0)
  }, [])

  return { state, error, result, jobId, uploadProgress, upload, reset }
}
