import { useCallback, useEffect, useRef, useState } from 'react'
import { getProgress } from '../api/workflow'
import type { WorkflowProgress } from '../types/workflow'

export function useWorkflowProgress(
  sessionId: string,
  enabled: boolean,
  onComplete: () => void,
) {
  const [progress, setProgress] = useState<WorkflowProgress | null>(null)
  const [error, setError] = useState<string | null>(null)
  const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null)
  // Use refs so poll() closure never goes stale without changing identity
  const onCompleteRef = useRef(onComplete)
  const enabledRef = useRef(enabled)

  useEffect(() => { onCompleteRef.current = onComplete })
  useEffect(() => { enabledRef.current = enabled })

  const stopPolling = useCallback(() => {
    if (intervalRef.current) {
      clearInterval(intervalRef.current)
      intervalRef.current = null
    }
  }, [])

  const poll = useCallback(async () => {
    try {
      const data = await getProgress(sessionId)
      setProgress(data)
      const done =
        data.session_status === 'completed' || data.session_status === 'failed'
      if (done) {
        stopPolling()
        // Only trigger a session refetch when WE were the ones actively polling
        // a running session. For sessions that are already completed when the
        // page loads (enabled=false), we just display the steps — no refetch.
        if (enabledRef.current) {
          onCompleteRef.current()
        }
      }
    } catch {
      setError('Failed to fetch progress.')
    }
  }, [sessionId, stopPolling])

  useEffect(() => {
    // Always fetch once so completed sessions show their step history
    poll()

    if (enabled) {
      intervalRef.current = setInterval(poll, 5000)
    }

    return stopPolling
  }, [enabled, poll, stopPolling])

  return { progress, error }
}
