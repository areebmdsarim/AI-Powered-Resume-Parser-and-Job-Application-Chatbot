import { Briefcase, CheckCircle2, GraduationCap, Mail, Phone, User, XCircle } from 'lucide-react'
import type { MatchResult, ParsedResume } from '../types'

interface Props {
  resume: ParsedResume
  match: MatchResult
}

export function SummaryCard({ resume, match }: Props) {
  const barColor = match.qualified ? 'bg-[var(--success)]' : 'bg-[var(--danger)]'

  return (
    <div className="w-full max-w-md rounded-xl border border-[var(--border)] bg-[var(--surface)] p-4 shadow-sm">
      <div className="flex items-center justify-between">
        <span className="text-sm font-semibold text-[var(--text)]">{match.role_title}</span>
        <span
          className={`flex items-center gap-1 rounded-md px-2 py-0.5 text-xs font-medium ${
            match.qualified
              ? 'bg-green-500/10 text-[var(--success)]'
              : 'bg-red-500/10 text-[var(--danger)]'
          }`}
        >
          {match.qualified ? <CheckCircle2 size={12} /> : <XCircle size={12} />}
          {match.qualified ? 'Qualified' : 'Not a fit yet'}
        </span>
      </div>

      <div className="mt-3">
        <div className="flex items-center justify-between text-xs text-[var(--text-muted)]">
          <span>Match confidence</span>
          <span className="font-semibold text-[var(--text)]">{match.confidence}%</span>
        </div>
        <div className="mt-1 h-2 w-full overflow-hidden rounded-full bg-[var(--surface-alt)]">
          <div
            className={`h-full rounded-full ${barColor} transition-all duration-700`}
            style={{ width: `${Math.min(100, match.confidence)}%` }}
          />
        </div>
      </div>

      <div className="mt-3 space-y-1 text-sm text-[var(--text-muted)]">
        {resume.name && (
          <div className="flex items-center gap-2">
            <User size={13} /> {resume.name}
          </div>
        )}
        {resume.email && (
          <div className="flex items-center gap-2">
            <Mail size={13} /> {resume.email}
          </div>
        )}
        {resume.phone && (
          <div className="flex items-center gap-2">
            <Phone size={13} /> {resume.phone}
          </div>
        )}
        {resume.experience_years != null && (
          <div className="flex items-center gap-2">
            <Briefcase size={13} /> {resume.experience_years} years experience
          </div>
        )}
        {resume.education.length > 0 && (
          <div className="flex items-start gap-2">
            <GraduationCap size={13} className="mt-0.5 shrink-0" />
            <span>{resume.education.join(', ')}</span>
          </div>
        )}
      </div>

      {match.matched_skills.length > 0 && (
        <div className="mt-3">
          <p className="mb-1 text-xs font-medium text-[var(--text-muted)]">Matched skills</p>
          <div className="flex flex-wrap gap-1.5">
            {match.matched_skills.map((s) => (
              <span
                key={s}
                className="rounded-md bg-green-500/10 px-2 py-0.5 text-xs text-[var(--success)]"
              >
                {s}
              </span>
            ))}
          </div>
        </div>
      )}

      {match.missing_skills.length > 0 && (
        <div className="mt-2">
          <p className="mb-1 text-xs font-medium text-[var(--text-muted)]">Missing skills</p>
          <div className="flex flex-wrap gap-1.5">
            {match.missing_skills.map((s) => (
              <span
                key={s}
                className="rounded-md bg-red-500/10 px-2 py-0.5 text-xs text-[var(--danger)]"
              >
                {s}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
