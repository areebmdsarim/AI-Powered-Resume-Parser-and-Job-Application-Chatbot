import { motion } from 'framer-motion'
import type { ChatMessage } from '../types'
import { RoleOptions } from './RoleOptions'
import { ConfirmButtons } from './ConfirmButtons'
import { SummaryCard } from './SummaryCard'

interface Props {
  message: ChatMessage
  interactive: boolean
  onSelectRole: (title: string) => void
  onConfirm: (yes: boolean) => void
}

export function MessageBubble({ message, interactive, onSelectRole, onConfirm }: Props) {
  const isBot = message.sender === 'bot'

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.25 }}
      className={`flex ${isBot ? 'justify-start' : 'justify-end'}`}
    >
      <div className={`flex max-w-[85%] flex-col gap-1.5 sm:max-w-[70%] ${isBot ? '' : 'items-end'}`}>
        <span className="px-1 text-[11px] font-medium uppercase tracking-wide text-[var(--text-muted)]">
          {isBot ? 'JobBot' : 'You'}
        </span>

        <div
          className={`rounded-xl px-4 py-2.5 text-sm leading-relaxed shadow-sm ${
            isBot
              ? 'rounded-tl-sm border border-[var(--border)] bg-[var(--bot-bubble)] text-[var(--text)]'
              : 'rounded-tr-sm bg-[var(--user-bubble)] text-white'
          }`}
        >
          {message.text}
        </div>

        {message.type === 'role_options' && message.payload?.roles && (
          <div className="w-full pt-1">
            <RoleOptions
              roles={message.payload.roles}
              onSelect={onSelectRole}
              disabled={!interactive}
            />
          </div>
        )}

        {message.type === 'confirm' && (
          <div className="pt-1">
            <ConfirmButtons onAnswer={onConfirm} disabled={!interactive} />
          </div>
        )}

        {message.type === 'summary' && message.payload?.resume && message.payload?.match && (
          <div className="pt-1">
            <SummaryCard resume={message.payload.resume} match={message.payload.match} />
          </div>
        )}
      </div>
    </motion.div>
  )
}
