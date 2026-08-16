import { useEffect, useMemo, useRef } from 'react'
import { AnimatePresence } from 'framer-motion'
import type { ChatMessage } from '../types'
import { MessageBubble } from './MessageBubble'
import { TypingIndicator } from './TypingIndicator'

interface Props {
  messages: ChatMessage[]
  botTyping: boolean
  onSelectRole: (title: string) => void
  onConfirm: (yes: boolean) => void
}

export function ChatWindow({ messages, botTyping, onSelectRole, onConfirm }: Props) {
  const bottomRef = useRef<HTMLDivElement>(null)

  const lastInteractiveId = useMemo(() => {
    const candidates = messages.filter(
      (m) => m.sender === 'bot' && (m.type === 'role_options' || m.type === 'confirm'),
    )
    return candidates.at(-1)?.id
  }, [messages])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, botTyping])

  return (
    <div className="flex-1 space-y-4 overflow-y-auto px-4 py-5 sm:px-6">
      <AnimatePresence initial={false}>
        {messages.map((m) => (
          <MessageBubble
            key={m.id}
            message={m}
            interactive={m.id === lastInteractiveId}
            onSelectRole={onSelectRole}
            onConfirm={onConfirm}
          />
        ))}
      </AnimatePresence>

      {botTyping && (
        <div className="flex flex-col gap-1.5">
          <span className="px-1 text-[11px] font-medium uppercase tracking-wide text-[var(--text-muted)]">
            JobBot
          </span>
          <TypingIndicator />
        </div>
      )}

      <div ref={bottomRef} />
    </div>
  )
}
