import { useEffect, useRef } from 'react'
import Card from '../atoms/Card'
import ChatMessageBubble from '../molecules/ChatMessageBubble'
import ChatInput from '../molecules/ChatInput'
import { useChat } from '../../hooks/useChat'

interface FollowUpChatProps {
  sessionId: string
}

export default function FollowUpChat({ sessionId }: FollowUpChatProps) {
  const { messages, sending, error, send } = useChat(sessionId, true)
  const bottomRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  return (
    <section>
      <h2 className="text-base font-medium text-gray-700 mb-4">Follow-up Chat</h2>
      <Card className="flex flex-col gap-4">
        <div className="flex flex-col gap-3 min-h-[120px] max-h-[400px] overflow-y-auto pr-1">
          {messages.length === 0 && (
            <p className="text-sm text-gray-400 text-center py-6">
              Ask anything about this company or the report.
            </p>
          )}
          {messages.map(msg => (
            <ChatMessageBubble key={msg.id} message={msg} />
          ))}
          {sending && (
            <div className="flex justify-start">
              <div className="rounded-2xl rounded-bl-sm bg-white border border-gray-100 px-4 py-3">
                <span className="flex gap-1">
                  <span className="h-2 w-2 rounded-full bg-gray-300 animate-bounce [animation-delay:0ms]" />
                  <span className="h-2 w-2 rounded-full bg-gray-300 animate-bounce [animation-delay:150ms]" />
                  <span className="h-2 w-2 rounded-full bg-gray-300 animate-bounce [animation-delay:300ms]" />
                </span>
              </div>
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        {error && <p className="text-xs text-red-500">{error}</p>}

        <ChatInput onSend={send} disabled={false} sending={sending} />
      </Card>
    </section>
  )
}
