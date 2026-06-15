import client from './client'
import type { ChatHistoryResponse, ChatMessage, SendMessageRequest } from '../types/chat'

export async function getChatHistory(sessionId: string): Promise<ChatHistoryResponse> {
  const res = await client.get<ChatHistoryResponse>(`/sessions/${sessionId}/chat`)
  return res.data
}

export async function sendMessage(
  sessionId: string,
  data: SendMessageRequest,
): Promise<ChatMessage> {
  const res = await client.post<ChatMessage>(`/sessions/${sessionId}/chat`, data)
  return res.data
}
