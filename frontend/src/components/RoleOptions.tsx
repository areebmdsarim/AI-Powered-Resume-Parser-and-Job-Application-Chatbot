import { motion } from 'framer-motion'
import { Briefcase, GraduationCap, Clock } from 'lucide-react'
import type { JobRole } from '../types'

interface Props {
  roles: JobRole[]
  onSelect: (title: string) => void
  disabled?: boolean
}

export function RoleOptions({ roles, onSelect, disabled }: Props) {
  return (
    <div className="grid gap-3 sm:grid-cols-2">
      {roles.map((role, i) => (
        <motion.button
          key={role.id}
          type="button"
          disabled={disabled}
          onClick={() => onSelect(role.title)}
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: i * 0.06 }}
          whileHover={disabled ? undefined : { y: -2 }}
          className="group flex flex-col gap-2 rounded-xl border p-4 text-left transition-all
                     border-[var(--border)] bg-[var(--surface)]
                     hover:border-[var(--brand)] hover:shadow-md
                     disabled:cursor-not-allowed disabled:opacity-60"
        >
          <div className="flex items-center gap-2">
            <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-[var(--brand-soft)] text-[var(--brand)]">
              <Briefcase size={16} />
            </span>
            <h4 className="font-semibold text-[var(--text)]">{role.title}</h4>
          </div>
          <p className="text-sm text-[var(--text-muted)] line-clamp-2">{role.description}</p>
          <div className="flex flex-wrap gap-1.5 pt-1">
            {role.required_skills.slice(0, 4).map((s) => (
              <span
                key={s}
                className="rounded-md bg-[var(--surface-alt)] px-2 py-0.5 text-xs text-[var(--text-muted)]"
              >
                {s}
              </span>
            ))}
            {role.required_skills.length > 4 && (
              <span className="rounded-full bg-[var(--surface-alt)] px-2 py-0.5 text-xs text-[var(--text-muted)]">
                +{role.required_skills.length - 4} more
              </span>
            )}
          </div>
          <div className="mt-1 flex items-center gap-3 text-xs text-[var(--text-muted)]">
            <span className="flex items-center gap-1">
              <Clock size={12} /> {role.min_experience_years}+ yrs
            </span>
            <span className="flex items-center gap-1">
              <GraduationCap size={12} /> {role.qualifications[0]}
            </span>
          </div>
        </motion.button>
      ))}
    </div>
  )
}
