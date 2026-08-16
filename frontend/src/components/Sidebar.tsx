import { motion } from 'framer-motion'
import { Check } from 'lucide-react'

const STEPS = [
  { key: 'apply', label: 'Get started' },
  { key: 'role', label: 'Choose a role' },
  { key: 'resume', label: 'Upload resume' },
  { key: 'review', label: 'Review match' },
  { key: 'done', label: 'Done' },
]

function stepIndexForState(state: string): number {
  switch (state) {
    case 'INIT':
    case 'AWAITING_APPLY_CONFIRM':
      return 0
    case 'AWAITING_ROLE_SELECTION':
      return 1
    case 'AWAITING_RESUME_UPLOAD':
      return 2
    case 'NOT_QUALIFIED_CHOICE':
    case 'AWAITING_CONTACT_CONFIRM':
      return 3
    case 'COMPLETE':
    case 'ENDED':
      return 4
    default:
      return 0
  }
}

export function Sidebar({ state }: { state: string }) {
  const activeIndex = stepIndexForState(state)

  return (
    <aside
      className="hidden w-72 shrink-0 flex-col justify-between border-r p-6 lg:flex
                 border-[var(--border)] bg-[var(--surface)]"
    >
      <div>
        <div className="flex items-center gap-3">
          <span className="flex h-9 w-9 items-center justify-center rounded-md bg-[var(--brand)] text-sm font-bold text-white">
            J
          </span>
          <div>
            <p className="font-bold text-[var(--text)]">JobBot</p>
            <p className="text-xs text-[var(--text-muted)]">Talent application chat</p>
          </div>
        </div>

        <p className="mt-6 text-sm leading-relaxed text-[var(--text-muted)]">
          Chat naturally, upload your resume, and I'll match you to the right role.
        </p>

        <div className="mt-8 space-y-1">
          {STEPS.map((step, i) => {
            const done = i < activeIndex
            const active = i === activeIndex
            return (
              <div key={step.key} className="flex items-center gap-3 py-2">
                <span
                  className={`flex h-6 w-6 shrink-0 items-center justify-center rounded-full text-xs font-semibold transition-colors
                    ${done ? 'bg-[var(--success)] text-white' : ''}
                    ${active ? 'bg-[var(--brand)] text-white' : ''}
                    ${!done && !active ? 'bg-[var(--surface-alt)] text-[var(--text-muted)]' : ''}`}
                >
                  {done ? <Check size={12} /> : i + 1}
                </span>
                <span
                  className={`text-sm ${
                    active ? 'font-semibold text-[var(--text)]' : 'text-[var(--text-muted)]'
                  }`}
                >
                  {step.label}
                </span>
                {active && (
                  <motion.span
                    layoutId="active-dot"
                    className="ml-auto h-1.5 w-1.5 rounded-full bg-[var(--brand)]"
                  />
                )}
              </div>
            )
          })}
        </div>
      </div>

      <p className="border-t border-[var(--border)] pt-3 text-xs text-[var(--text-muted)]">
        Resume parsing runs on this server. Nothing is sent to a third party.
      </p>
    </aside>
  )
}
