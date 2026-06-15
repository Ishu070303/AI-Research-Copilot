import { useRef, useState } from 'react'
import { FiSend } from 'react-icons/fi'

interface ChatInputProps {
  onSend: (content: string) => void
  disabled?: boolean
  sending?: boolean
}

export default function ChatInput({ onSend, disabled, sending }: ChatInputProps) {
  const [value, setValue] = useState('')
  const textareaRef = useRef<HTMLTextAreaElement>(null)

  const submit = () => {
    const trimmed = value.trim()
    if (!trimmed || disabled || sending) return
    onSend(trimmed)
    setValue('')
    if (textareaRef.current) textareaRef.current.style.height = 'auto'
  }

  return (
    <div className="flex gap-3 items-end">
      <textarea
        ref={textareaRef}
        value={value}
        onChange={e => {
          setValue(e.target.value)
          e.target.style.height = 'auto'
          e.target.style.height = `${e.target.scrollHeight}px`
        }}
        onKeyDown={e => {
          if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault()
            submit()
          }
        }}
        placeholder="Ask a follow-up question…"
        rows={1}
        disabled={disabled || sending}
        className="flex-1 resize-none rounded-xl border border-gray-200 px-4 py-2.5 text-sm text-gray-800 placeholder-gray-400 transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent disabled:opacity-60 max-h-40 overflow-y-auto"
      />
      <button
        onClick={submit}
        disabled={!value.trim() || disabled || sending}
        className="shrink-0 flex items-center justify-center h-10 w-10 rounded-xl bg-primary text-white transition-all duration-200 hover:opacity-90 disabled:opacity-40 disabled:cursor-not-allowed"
      >
        {sending ? (
          <span className="flex gap-0.5">
            <span className="h-1.5 w-1.5 rounded-full bg-white animate-bounce [animation-delay:0ms]" />
            <span className="h-1.5 w-1.5 rounded-full bg-white animate-bounce [animation-delay:150ms]" />
            <span className="h-1.5 w-1.5 rounded-full bg-white animate-bounce [animation-delay:300ms]" />
          </span>
        ) : (
          <FiSend className="h-4 w-4" />
        )}
      </button>
    </div>
  )
}
