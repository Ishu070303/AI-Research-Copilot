import { useCallback, useEffect, useState } from 'react'
import { getChatHistory, sendMessage } from '../api/chat'
import type { ChatMessage } from '../types/chat'

export function useChat(sessionId: string, enabled: boolean) {
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [sending, setSending] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const loadHistory = useCallback(async () => {
    if (!enabled) return
    try {
      const data = await getChatHistory(sessionId)
      setMessages(data.messages)
    } catch
     (error) {
      // ignore - cause there is no chat history yet
    }
  }, [sessionId, enabled])

  useEffect(() => { loadHistory() }, [loadHistory])

  const send = useCallback(async (content: string) => {
    setSending(true)
    setError(null)
    const optimistic: ChatMessage = {
      id: Date.now(),
      session_id: sessionId,
      role: 'user',
      content,
      created_at: new Date().toISOString(),
    }
    setMessages(prev => [...prev, optimistic])
    try {
      const reply = await sendMessage(sessionId, { content })
      setMessages(prev => [...prev, reply])
    } catch {
      setMessages(prev => prev.filter(m => m.id !== optimistic.id))
      setError('Failed to send message. Please try again.')
    } finally {
      setSending(false)
    }
  }, [sessionId])

  return { messages, sending, error, send }
}
