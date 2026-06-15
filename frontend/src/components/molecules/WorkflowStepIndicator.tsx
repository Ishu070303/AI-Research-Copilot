import { FiCheck, FiX } from 'react-icons/fi'
import type { WorkflowStep } from '../../types/workflow'
import { STEP_LABELS } from '../../utils/formatters'

interface WorkflowStepIndicatorProps {
  step: WorkflowStep
  isLast?: boolean
}

function StatusDot({ status }: { status: WorkflowStep['status'] }) {
  if (status === 'completed') {
    return (
      <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-primary text-white">
        <FiCheck className="h-3.5 w-3.5 stroke-[2.5]" />
      </span>
    )
  }
  if (status === 'failed') {
    return (
      <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-red-500 text-white">
        <FiX className="h-3.5 w-3.5 stroke-[2.5]" />
      </span>
    )
  }
  if (status === 'running') {
    return (
      <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-amber-100">
        <span className="h-3 w-3 rounded-full bg-amber-500 animate-pulse" />
      </span>
    )
  }
  return (
    <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-gray-100">
      <span className="h-2.5 w-2.5 rounded-full bg-gray-300" />
    </span>
  )
}

export default function WorkflowStepIndicator({ step, isLast }: WorkflowStepIndicatorProps) {
  const label = STEP_LABELS[step.step_name] ?? step.step_name

  return (
    <div className="flex items-start gap-3">
      <div className="flex flex-col items-center">
        <StatusDot status={step.status} />
        {!isLast && <div className="mt-1 w-px flex-1 bg-gray-200 min-h-[1.5rem]" />}
      </div>
      <div className="pb-4 min-w-0">
        <p
          className={`text-sm font-medium ${
            step.status === 'completed'
              ? 'text-primary'
              : step.status === 'running'
              ? 'text-amber-600'
              : step.status === 'failed'
              ? 'text-red-500'
              : 'text-gray-400'
          }`}
        >
          {label}
        </p>
        {step.status === 'running' && (
          <p className="mt-0.5 text-xs text-gray-400">In progress…</p>
        )}
        {step.status === 'failed' && step.error && (
          <p className="mt-0.5 text-xs text-red-400 truncate">{step.error}</p>
        )}
      </div>
    </div>
  )
}
