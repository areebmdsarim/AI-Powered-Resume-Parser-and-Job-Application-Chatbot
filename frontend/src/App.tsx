import { useEffect, useState } from 'react'
import { AlertTriangle } from 'lucide-react'
import { useChat } from './hooks/useChat'
import { Sidebar } from './components/Sidebar'
import { ChatWindow } from './components/ChatWindow'
import { ChatInput } from './components/ChatInput'
import { ThemeToggle } from './components/ThemeToggle'

function useDarkMode() {
  const [dark, setDark] = useState(() => {
    const stored = localStorage.getItem('jobbot-theme')
    if (stored) return stored === 'dark'
    return window.matchMedia('(prefers-color-scheme: dark)').matches
  })

  useEffect(() => {
    document.documentElement.classList.toggle('dark', dark)
    localStorage.setItem('jobbot-theme', dark ? 'dark' : 'light')
  }, [dark])

  return { dark, toggle: () => setDark((d) => !d) }
}

export default function App() {
  const { dark, toggle } = useDarkMode()
  const { messages, state, botTyping, error, send, upload, selectRole } = useChat()

  const disabled = botTyping || state === 'INIT'
  const awaitingUpload = state === 'AWAITING_RESUME_UPLOAD'

  return (
    <div className="flex h-screen w-full bg-[var(--bg)]">
      <Sidebar state={state} />

      <div className="flex min-w-0 flex-1 flex-col">
        <header className="flex items-center justify-between border-b border-[var(--border)] bg-[var(--surface)] px-4 py-3 sm:px-6">
          <div className="flex items-center gap-2 lg:hidden">
            <span className="flex h-8 w-8 items-center justify-center rounded-md bg-[var(--brand)] text-sm font-bold text-white">
              J
            </span>
            <span className="font-semibold text-[var(--text)]">JobBot</span>
          </div>
          <span className="hidden text-sm font-medium text-[var(--text-muted)] lg:block">
            Talent application chat
          </span>
          <ThemeToggle dark={dark} onToggle={toggle} />
        </header>

        {error && (
          <div className="flex items-center gap-2 bg-red-500/10 px-4 py-2 text-sm text-[var(--danger)] sm:px-6">
            <AlertTriangle size={14} />
            {error}
          </div>
        )}

        <ChatWindow
          messages={messages}
          botTyping={botTyping}
          onSelectRole={selectRole}
          onConfirm={(yes) => send(yes ? 'yes' : 'no')}
        />

        <ChatInput
          onSend={send}
          onUpload={upload}
          disabled={disabled}
          awaitingUpload={awaitingUpload}
        />
      </div>
    </div>
  )
}
