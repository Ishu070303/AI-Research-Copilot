import { useCallback, useEffect, useRef, useState } from 'react'
import { getSession, listSessions } from '../api/sessions'
import type { SessionResponse } from '../types/session'

export function useSessionList() {
  const [sessions, setSessions] = useState<SessionResponse[]>([])
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const fetch = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await listSessions()
      setSessions(data.sessions)
      setTotal(data.total)
    } catch {
      setError('Failed to load sessions.')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { fetch() }, [fetch])

  return { sessions, total, loading, error, refetch: fetch }
}

export function useSession(id: string) {
  const [session, setSession] = useState<SessionResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  // Track whether initial load has completed so refetch() doesn't
  // set loading=true and unmount children (which causes an infinite loop
  // when WorkflowProgressTracker remounts and polls again).
  const loadedOnce = useRef(false)

  const fetch = useCallback(async () => {
    if (!loadedOnce.current) setLoading(true)
    setError(null)
    try {
      const data = await getSession(id)
      setSession(data)
      loadedOnce.current = true
    } catch {
      setError('Session not found.')
    } finally {
      setLoading(false)
    }
  }, [id])

  useEffect(() => { fetch() }, [fetch])

  return { session, loading, error, refetch: fetch }
}
