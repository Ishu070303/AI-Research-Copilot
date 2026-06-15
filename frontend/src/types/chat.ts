export type MessageRole = 'user' | 'assistant'

export interface ChatMessage {
  id: number
  session_id: string
  role: MessageRole
  content: string
  created_at: string
}

export interface ChatHistoryResponse {
  session_id: string
  messages: ChatMessage[]
}

export interface SendMessageRequest {
  content: string
}
