import client from './client'
import type {
  CancelSessionResponse,
  CreateSessionRequest,
  RunSessionResponse,
  SessionListResponse,
  SessionResponse,
} from '../types/session'

export async function createSession(data: CreateSessionRequest): Promise<SessionResponse> {
  const res = await client.post<SessionResponse>('/sessions', data)
  return res.data
}

export async function runSession(id: string): Promise<RunSessionResponse> {
  const res = await client.post<RunSessionResponse>(`/sessions/${id}/run`)
  return res.data
}

export async function listSessions(): Promise<SessionListResponse> {
  const res = await client.get<SessionListResponse>('/sessions')
  return res.data
}

export async function getSession(id: string): Promise<SessionResponse> {
  const res = await client.get<SessionResponse>(`/sessions/${id}`)
  return res.data
}

export async function cancelSession(id: string): Promise<CancelSessionResponse> {
  const res = await client.post<CancelSessionResponse>(`/sessions/${id}/cancel`)
  return res.data
}
