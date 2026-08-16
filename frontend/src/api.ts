import axios from 'axios'
import type { ChatResponse } from './types'

const BASE_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

const client = axios.create({ baseURL: BASE_URL })

export async function startChat(): Promise<ChatResponse> {
  const { data } = await client.post<ChatResponse>('/api/chat/start')
  return data
}

export async function sendMessage(
  sessionId: string,
  message: string,
): Promise<ChatResponse> {
  const { data } = await client.post<ChatResponse>('/api/chat/message', {
    session_id: sessionId,
    message,
  })
  return data
}

export async function uploadResume(
  sessionId: string,
  file: File,
): Promise<ChatResponse> {
  const form = new FormData()
  form.append('file', file)
  const { data } = await client.post<ChatResponse>(
    `/api/chat/upload-resume?session_id=${encodeURIComponent(sessionId)}`,
    form,
    { headers: { 'Content-Type': 'multipart/form-data' } },
  )
  return data
}
