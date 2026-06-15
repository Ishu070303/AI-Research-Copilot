import type { ReactNode } from 'react'

interface SessionFormFieldProps {
  label: string
  htmlFor: string
  required?: boolean
  children: ReactNode
}

export default function SessionFormField({
  label,
  htmlFor,
  required,
  children,
}: SessionFormFieldProps) {
  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={htmlFor} className="text-sm font-medium text-gray-700">
        {label}
        {required && <span className="ml-0.5 text-red-400">*</span>}
      </label>
      {children}
    </div>
  )
}
