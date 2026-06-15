import type { TextareaHTMLAttributes } from 'react'

interface TextAreaProps extends TextareaHTMLAttributes<HTMLTextAreaElement> {
  error?: string
}

export default function TextArea({ error, className = '', ...props }: TextAreaProps) {
  return (
    <div className="w-full">
      <textarea
        className={`w-full rounded-xl border px-4 py-2.5 text-sm text-gray-800 placeholder-gray-400 transition-all duration-200 resize-none
          focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent
          ${error ? 'border-red-400' : 'border-gray-200'}
          ${className}`}
        {...props}
      />
      {error && <p className="mt-1 text-xs text-red-500">{error}</p>}
    </div>
  )
}
