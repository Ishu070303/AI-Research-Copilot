export interface ReportSections {
  company_overview: string
  products_and_services: string
  target_customers: string
  business_signals: string
  risks_and_challenges: string
  suggested_discovery_questions: string[]
  suggested_outreach_strategy: string
  unknowns: string[]
  sources: string[]
}

export type SessionStatus = 'pending' | 'running' | 'completed' | 'failed' | 'cancelled'

export interface CancelSessionResponse {
  session_id: string
  message: string
}

export interface SessionResponse {
  id: string
  company_name: string
  website: string
  objective: string
  status: SessionStatus
  created_at: string
  updated_at: string
  report: ReportSections | null
}

export interface SessionListResponse {
  sessions: SessionResponse[]
  total: number
}

export interface CreateSessionRequest {
  company_name: string
  website: string
  objective: string
}

export interface RunSessionResponse {
  session_id: string
  message: string
}

export interface ApiError {
  error: string
  detail: string
}
