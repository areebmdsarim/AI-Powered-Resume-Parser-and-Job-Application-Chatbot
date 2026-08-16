import { Check, X } from 'lucide-react'

interface Props {
  onAnswer: (yes: boolean) => void
  disabled?: boolean
}

export function ConfirmButtons({ onAnswer, disabled }: Props) {
  return (
    <div className="flex gap-2 pt-1">
      <button
        type="button"
        disabled={disabled}
        onClick={() => onAnswer(true)}
        className="flex items-center gap-1.5 rounded-md bg-[var(--brand)] px-4 py-2 text-sm
                   font-medium text-white transition hover:bg-[var(--brand-dark)]
                   disabled:cursor-not-allowed disabled:opacity-60"
      >
        <Check size={14} /> Yes
      </button>
      <button
        type="button"
        disabled={disabled}
        onClick={() => onAnswer(false)}
        className="flex items-center gap-1.5 rounded-md border border-[var(--border)] px-4 py-2
                   text-sm font-medium text-[var(--text)] transition hover:border-[var(--danger)]
                   hover:text-[var(--danger)] disabled:cursor-not-allowed disabled:opacity-60"
      >
        <X size={14} /> No
      </button>
    </div>
  )
}
