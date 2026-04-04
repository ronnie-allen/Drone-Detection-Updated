import { useEffect, useRef, useState, useCallback } from 'react'
import { WSProgressMessage } from '../types'

export function useWebSocket(jobId: string | null) {
  const [progress, setProgress] = useState<WSProgressMessage | null>(null)
  const [connected, setConnected] = useState(false)
  const wsRef = useRef<WebSocket | null>(null)

  const connect = useCallback(() => {
    if (!jobId) return

    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const wsUrl = `${protocol}//${window.location.host}/ws/progress/${jobId}`
    const ws = new WebSocket(wsUrl)
    wsRef.current = ws

    ws.onopen = () => setConnected(true)
    ws.onclose = () => setConnected(false)
    ws.onerror = () => setConnected(false)

    ws.onmessage = (event) => {
      try {
        const data: WSProgressMessage = JSON.parse(event.data)
        setProgress(data)
      } catch {
        // ignore malformed messages
      }
    }
  }, [jobId])

  useEffect(() => {
    if (jobId) {
      connect()
    }
    return () => {
      wsRef.current?.close()
    }
  }, [jobId, connect])

  return { progress, connected }
}
