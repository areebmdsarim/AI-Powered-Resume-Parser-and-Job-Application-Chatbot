export interface JobRole {
  id: string
  title: string
  description: string
  required_skills: string[]
  preferred_skills: string[]
  min_experience_years: number
  qualifications: string[]
}

export interface ParsedResume {
  name: string | null
  email: string | null
  phone: string | null
  skills: string[]
  education: string[]
  experience_years: number | null
  raw_text: string
}

export interface MatchResult {
  role_id: string
  role_title: string
  qualified: boolean
  confidence: number
  matched_skills: string[]
  missing_skills: string[]
  skill_score: number
  experience_score: number
  education_score: number
  notes: string[]
}

export type MessageType =
  | 'text'
  | 'role_options'
  | 'resume_prompt'
  | 'confirm'
  | 'summary'

export interface ChatMessage {
  sender: 'bot' | 'user'
  text: string
  type: MessageType
  payload?: {
    roles?: JobRole[]
    role_id?: string
    resume?: ParsedResume
    match?: MatchResult
  } | null
  id?: string
}

export interface ChatResponse {
  session_id: string
  messages: ChatMessage[]
  state: string
  awaiting?: string | null
}
