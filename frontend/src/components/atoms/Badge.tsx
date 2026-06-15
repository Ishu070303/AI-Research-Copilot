import type { SessionStatus } from '../../types/session'

interface BadgeProps {
  status: SessionStatus
}

const config: Record<SessionStatus, { label: string; className: string }> = {
  pending: {
    label: 'Pending',
    className: 'bg-gray-100 text-gray-500',
  },
  running: {
    label: 'Running',
    className: 'bg-amber-50 text-amber-600 animate-pulse',
  },
  completed: {
    label: 'Completed',
    className: 'bg-green-50 text-primary',
  },
  failed: {
    label: 'Failed',
    className: 'bg-red-50 text-red-500',
  },
  cancelled: {
    label: 'Cancelled',
    className: 'bg-gray-100 text-gray-400',
  },
}

export default function Badge({ status }: BadgeProps) {
  const { label, className } = config[status]
  return (
    <span
      className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${className}`}
    >
      {label}
    </span>
  )
}
