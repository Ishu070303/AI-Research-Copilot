import type { ReactNode } from 'react'

interface ErrorMessageProps {
  title?: string
  message: string
  action?: ReactNode
}

export default function ErrorMessage({
  title = 'Something went wrong',
  message,
  action,
}: ErrorMessageProps) {
  return (
    <div className="rounded-2xl border border-red-100 bg-red-50 p-6 text-center">
      <p className="text-sm font-medium text-red-600">{title}</p>
      <p className="mt-1 text-sm text-red-500">{message}</p>
      {action && <div className="mt-4">{action}</div>}
    </div>
  )
}
