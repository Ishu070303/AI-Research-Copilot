export type StepName =
  | 'planner'
  | 'researcher'
  | 'analyzer'
  | 'quality_check'
  | 'report_generator'

export type StepStatus = 'pending' | 'running' | 'completed' | 'failed'

export interface WorkflowStep {
  step_name: StepName
  status: StepStatus
  output: Record<string, unknown> | null
  error: string | null
  started_at: string | null
  completed_at: string | null
}

export interface WorkflowProgress {
  session_id: string
  session_status: 'pending' | 'running' | 'completed' | 'failed'
  current_step: string
  steps: WorkflowStep[]
}
