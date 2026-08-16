import { useCallback, useEffect, useRef, useState } from 'react'
import { sendMessage, startChat, uploadResume } from '../api'
import type { ChatMessage } from '../types'

let idCounter = 0
function nextId(): string {
  idCounter += 1
  return `msg-${idCounter}`
}

function withIds(messages: ChatMessage[]): ChatMessage[] {
  return messages.map((m) => ({ ...m, id: nextId() }))
}

export function useChat() {
  const [sessionId, setSessionId] = useState<string | null>(null)
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [state, setState] = useState<string>('INIT')
  const [botTyping, setBotTyping] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const initialized = useRef(false)

  useEffect(() => {
    if (initialized.current) return
    initialized.current = true

    startChat()
      .then((res) => {
        setSessionId(res.session_id)
        setState(res.state)
        setMessages(withIds(res.messages))
      })
      .catch(() => setError('Could not reach the chatbot server. Is the backend running?'))
  }, [])

  const runBotTurn = useCallback(async (task: () => Promise<{
    session_id: string
    messages: ChatMessage[]
    state: string
  }>) => {
    setBotTyping(true)
    try {
      const res = await task()
      setState(res.state)
      setMessages((prev) => [...prev, ...withIds(res.messages)])
      setError(null)
    } catch {
      setError('Something went wrong talking to the server. Please try again.')
    } finally {
      setBotTyping(false)
    }
  }, [])

  const send = useCallback(
    async (text: string) => {
      if (!sessionId || !text.trim()) return
      setMessages((prev) => [...prev, { sender: 'user', text, type: 'text', id: nextId() }])
      await runBotTurn(() => sendMessage(sessionId, text))
    },
    [sessionId, runBotTurn],
  )

  const upload = useCallback(
    async (file: File) => {
      if (!sessionId) return
      setMessages((prev) => [
        ...prev,
        { sender: 'user', text: `Uploaded: ${file.name}`, type: 'text', id: nextId() },
      ])
      await runBotTurn(() => uploadResume(sessionId, file))
    },
    [sessionId, runBotTurn],
  )

  const selectRole = useCallback(
    async (title: string) => {
      await send(title)
    },
    [send],
  )

  return { sessionId, messages, state, botTyping, error, send, upload, selectRole }
}
