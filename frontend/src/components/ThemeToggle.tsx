import { Moon, Sun } from 'lucide-react'

interface Props {
  dark: boolean
  onToggle: () => void
}

export function ThemeToggle({ dark, onToggle }: Props) {
  return (
    <button
      onClick={onToggle}
      aria-label="Toggle dark mode"
      className="flex h-9 w-9 items-center justify-center rounded-md border transition-colors
                 border-[var(--border)] bg-[var(--surface)] text-[var(--text-muted)]
                 hover:text-[var(--brand)] hover:border-[var(--brand)]"
    >
      {dark ? <Sun size={16} /> : <Moon size={16} />}
    </button>
  )
}
