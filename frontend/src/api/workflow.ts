import client from './client'
import type { WorkflowProgress } from '../types/workflow'

export async function getProgress(sessionId: string): Promise<WorkflowProgress> {
  const res = await client.get<WorkflowProgress>(`/sessions/${sessionId}/progress`)
  return res.data
}
