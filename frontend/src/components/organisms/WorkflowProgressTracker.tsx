import Card from '../atoms/Card'
import Spinner from '../atoms/Spinner'
import WorkflowStepIndicator from '../molecules/WorkflowStepIndicator'
import { useWorkflowProgress } from '../../hooks/useWorkflowProgress'

interface WorkflowProgressTrackerProps {
  sessionId: string
  isRunning: boolean
  onComplete: () => void
}

export default function WorkflowProgressTracker({
  sessionId,
  isRunning,
  onComplete,
}: WorkflowProgressTrackerProps) {
  const { progress } = useWorkflowProgress(sessionId, isRunning, onComplete)

  if (!progress) {
    return (
      <Card>
        <div className="flex items-center gap-3 py-2">
          <Spinner size="sm" />
          <span className="text-sm text-gray-500">Loading progress…</span>
        </div>
      </Card>
    )
  }

  return (
    <Card>
      <div className="flex items-center gap-2 mb-5">
        {isRunning && <Spinner size="sm" />}
        <h3 className="text-sm font-medium text-gray-700">
          {isRunning ? 'Research in progress' : 'Research complete'}
        </h3>
      </div>
      <div>
        {progress.steps.map((step, i) => (
          <WorkflowStepIndicator
            key={step.step_name}
            step={step}
            isLast={i === progress.steps.length - 1}
          />
        ))}
      </div>
    </Card>
  )
}
