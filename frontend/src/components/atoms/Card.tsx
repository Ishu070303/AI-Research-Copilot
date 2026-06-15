import type { HTMLAttributes, ReactNode } from 'react'

interface CardProps extends HTMLAttributes<HTMLDivElement> {
  children: ReactNode
  variant?: 'white' | 'cream'
}

export default function Card({
  children,
  variant = 'white',
  className = '',
  ...props
}: CardProps) {
  const bg = variant === 'cream' ? 'bg-secondary' : 'bg-white'
  return (
    <div
      className={`rounded-2xl shadow-sm border border-gray-100 p-6 ${bg} ${className}`}
      {...props}
    >
      {children}
    </div>
  )
}
