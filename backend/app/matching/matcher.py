"""Scores a parsed resume against a job role and produces a MatchResult.

Weighted scoring:
  - skills      60%, overlap between resume skills and role required skills
  - experience  25%, years of experience vs role minimum (capped at 1.0)
  - education   15%, whether any qualification keyword appears in the
                      resume's education text

A candidate is "qualified" when the overall confidence clears
``QUALIFY_THRESHOLD`` *and* covers at least ``MIN_SKILL_COVERAGE`` of the
required skills, so a strong-experience/weak-skills resume can't sneak
through on experience alone.
"""
from __future__ import annotations

from app.models import JobRole, MatchResult, ParsedResume

SKILL_WEIGHT = 0.60
EXPERIENCE_WEIGHT = 0.25
EDUCATION_WEIGHT = 0.15

QUALIFY_THRESHOLD = 60.0
MIN_SKILL_COVERAGE = 0.4


def _score_skills(resume_skills: list[str], role: JobRole) -> tuple[float, list[str], list[str]]:
    resume_set = {s.lower() for s in resume_skills}
    required = [s.lower() for s in role.required_skills]
    preferred = [s.lower() for s in role.preferred_skills]

    matched = [s for s in required if s in resume_set]
    missing = [s for s in required if s not in resume_set]
    bonus_matched = [s for s in preferred if s in resume_set]

    if not required:
        return 1.0, matched, missing

    base = len(matched) / len(required)
    bonus = (len(bonus_matched) / len(preferred)) * 0.15 if preferred else 0.0
    score = min(1.0, base + bonus)
    return score, matched, missing


def _score_experience(years: float | None, min_years: float) -> float:
    if min_years <= 0:
        return 1.0
    if years is None:
        return 0.0
    return max(0.0, min(1.0, years / min_years))


def _score_education(education_lines: list[str], qualifications: list[str]) -> float:
    if not qualifications:
        return 1.0
    text = " | ".join(education_lines).lower()
    return 1.0 if any(q.lower() in text for q in qualifications) else 0.3


def match_resume_to_role(resume: ParsedResume, role: JobRole) -> MatchResult:
    skill_score, matched, missing = _score_skills(resume.skills, role)
    experience_score = _score_experience(resume.experience_years, role.min_experience_years)
    education_score = _score_education(resume.education, role.qualifications)

    confidence = (
        skill_score * SKILL_WEIGHT
        + experience_score * EXPERIENCE_WEIGHT
        + education_score * EDUCATION_WEIGHT
    ) * 100

    skill_coverage = (len(matched) / len(role.required_skills)) if role.required_skills else 1.0
    qualified = confidence >= QUALIFY_THRESHOLD and skill_coverage >= MIN_SKILL_COVERAGE

    notes = []
    if resume.experience_years is None:
        notes.append("Could not determine years of experience from the resume.")
    if not resume.education:
        notes.append("No education section detected.")

    return MatchResult(
        role_id=role.id,
        role_title=role.title,
        qualified=qualified,
        confidence=round(confidence, 1),
        matched_skills=matched,
        missing_skills=missing,
        skill_score=round(skill_score * 100, 1),
        experience_score=round(experience_score * 100, 1),
        education_score=round(education_score * 100, 1),
        notes=notes,
    )


def match_resume_to_all_roles(resume: ParsedResume, roles: list[JobRole]) -> list[MatchResult]:
    results = [match_resume_to_role(resume, role) for role in roles]
    return sorted(results, key=lambda r: r.confidence, reverse=True)
