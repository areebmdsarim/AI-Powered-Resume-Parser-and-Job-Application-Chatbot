import { useRef, useState, type DragEvent, type FormEvent } from 'react'
import { motion } from 'framer-motion'
import { FileText, Paperclip, Send, UploadCloud } from 'lucide-react'

interface Props {
  onSend: (text: string) => void
  onUpload: (file: File) => void
  disabled: boolean
  awaitingUpload: boolean
}

const ACCEPTED = '.pdf,.txt'

export function ChatInput({ onSend, onUpload, disabled, awaitingUpload }: Props) {
  const [text, setText] = useState('')
  const [dragOver, setDragOver] = useState(false)
  const fileInputRef = useRef<HTMLInputElement>(null)

  function handleSubmit(e: FormEvent) {
    e.preventDefault()
    if (!text.trim() || disabled) return
    onSend(text.trim())
    setText('')
  }

  function handleFiles(files: FileList | null) {
    if (files && files[0]) onUpload(files[0])
  }

  function handleDrop(e: DragEvent<HTMLDivElement>) {
    e.preventDefault()
    setDragOver(false)
    handleFiles(e.dataTransfer.files)
  }

  return (
    <div className="border-t border-[var(--border)] bg-[var(--surface)] p-3 sm:p-4">
      {awaitingUpload && (
        <motion.div
          initial={{ opacity: 0, height: 0 }}
          animate={{ opacity: 1, height: 'auto' }}
          onDragOver={(e) => {
            e.preventDefault()
            setDragOver(true)
          }}
          onDragLeave={() => setDragOver(false)}
          onDrop={handleDrop}
          onClick={() => fileInputRef.current?.click()}
          className={`mb-3 flex cursor-pointer flex-col items-center justify-center gap-1.5 rounded-xl
                      border-2 border-dashed p-5 text-center transition-colors
                      ${dragOver ? 'border-[var(--brand)] bg-[var(--brand-soft)]' : 'border-[var(--border)] bg-[var(--surface-alt)]'}`}
        >
          <UploadCloud className="text-[var(--brand)]" size={22} />
          <p className="text-sm font-medium text-[var(--text)]">
            Drag & drop your resume, or click to browse
          </p>
          <p className="flex items-center gap-1 text-xs text-[var(--text-muted)]">
            <FileText size={12} /> PDF or TXT, up to 5MB
          </p>
        </motion.div>
      )}

      <form onSubmit={handleSubmit} className="flex items-center gap-2">
        <input
          ref={fileInputRef}
          type="file"
          accept={ACCEPTED}
          className="hidden"
          onChange={(e) => handleFiles(e.target.files)}
        />
        <button
          type="button"
          onClick={() => fileInputRef.current?.click()}
          disabled={disabled}
          title="Attach resume"
          className="flex h-10 w-10 shrink-0 items-center justify-center rounded-md border
                     border-[var(--border)] text-[var(--text-muted)] transition
                     hover:border-[var(--brand)] hover:text-[var(--brand)]
                     disabled:cursor-not-allowed disabled:opacity-50"
        >
          <Paperclip size={16} />
        </button>
        <input
          value={text}
          onChange={(e) => setText(e.target.value)}
          disabled={disabled}
          placeholder="Type your message…"
          className="flex-1 rounded-md border border-[var(--border)] bg-[var(--bg)] px-4 py-2.5
                     text-sm text-[var(--text)] outline-none transition
                     focus:border-[var(--brand)]
                     disabled:cursor-not-allowed disabled:opacity-60"
        />
        <button
          type="submit"
          disabled={disabled || !text.trim()}
          className="flex h-10 w-10 shrink-0 items-center justify-center rounded-md
                     bg-[var(--brand)] text-white transition hover:bg-[var(--brand-dark)]
                     disabled:cursor-not-allowed disabled:opacity-50"
        >
          <Send size={16} />
        </button>
      </form>
    </div>
  )
}
