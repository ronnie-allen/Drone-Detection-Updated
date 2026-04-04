import { useEffect, useRef, useState, useCallback } from 'react'
import { WSProgressMessage } from '../types'

const MAX_RETRIES = 5
const RETRY_DELAYS = [1000, 2000, 4000, 8000, 16000]

export function useWebSocket(jobId: string | null) {
  const [progress, setProgress] = useState<WSProgressMessage | null>(null)
  const [connected, setConnected] = useState(false)
  const wsRef = useRef<WebSocket | null>(null)
  const retryCountRef = useRef(0)
  const reconnectTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null)

  const cleanup = useCallback(() => {
    if (reconnectTimerRef.current) {
      clearTimeout(reconnectTimerRef.current)
      reconnectTimerRef.current = null
    }
    wsRef.current?.close()
    wsRef.current = null
  }, [])

  const connect = useCallback(() => {
    if (!jobId) return
    cleanup()

    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const wsUrl = `${protocol}//${window.location.host}/ws/progress/${jobId}`
    const ws = new WebSocket(wsUrl)
    wsRef.current = ws

    ws.onopen = () => {
      setConnected(true)
      retryCountRef.current = 0
    }
    ws.onclose = () => {
      setConnected(false)
      if (retryCountRef.current < MAX_RETRIES && jobId) {
        const delay = RETRY_DELAYS[retryCountRef.current] || RETRY_DELAYS[RETRY_DELAYS.length - 1]
        retryCountRef.current++
        reconnectTimerRef.current = setTimeout(() => connect(), delay)
      }
    }
    ws.onerror = () => setConnected(false)

    ws.onmessage = (event) => {
      try {
        const data: WSProgressMessage = JSON.parse(event.data)
        setProgress(data)
      } catch {
        // ignore malformed messages
      }
    }
  }, [jobId, cleanup])

  useEffect(() => {
    if (jobId) {
      connect()
    }
    return () => cleanup()
  }, [jobId, connect, cleanup])

  return { progress, connected }
}
