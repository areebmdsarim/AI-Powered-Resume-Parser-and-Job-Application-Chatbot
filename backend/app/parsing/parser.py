"""Extracts structured fields (name, email, phone, skills, education,
experience) from raw resume text using spaCy NER + targeted regex/section
heuristics. No network calls. Everything runs locally.
"""
from __future__ import annotations

import re
from datetime import date
from functools import lru_cache

import spacy

from app.models import ParsedResume
from app.parsing.skills_db import extract_skills

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
PHONE_RE = re.compile(r"\+?\d[\d\-.\s()]{7,14}\d")
YEARS_EXPERIENCE_RE = re.compile(
    r"(\d+(?:\.\d+)?)\+?\s*(?:years|yrs)\.?\s*(?:of)?\s*experience", re.IGNORECASE
)
DATE_RANGE_RE = re.compile(
    r"(?P<start>(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s*\d{4}|\d{4})"
    r"\s*(?:-|–|to)\s*"
    r"(?P<end>present|current|(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s*\d{4}|\d{4})",
    re.IGNORECASE,
)

SECTION_HEADERS = [
    "education", "experience", "work experience", "employment history",
    "skills", "technical skills", "projects", "certifications",
    "summary", "objective", "achievements", "publications", "awards",
]

_SECTION_HEADER_SET = {h.lower() for h in SECTION_HEADERS}
_HEADER_SPLIT_RE = re.compile(r"\s*(?:&|/|,|\band\b)\s*", re.IGNORECASE)

_OTHER_HEADERS = [h for h in SECTION_HEADERS if h != "education"]
_INLINE_HEADER_RE = re.compile(
    r"\b(?:" + "|".join(re.escape(h) for h in sorted(_OTHER_HEADERS, key=len, reverse=True)) + r")\b",
    re.IGNORECASE,
)


@lru_cache(maxsize=1)
def _nlp():
    return spacy.load("en_core_web_sm")


def parse_resume(text: str) -> ParsedResume:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    sections = _split_sections(text)

    return ParsedResume(
        name=_extract_name(text),
        email=_extract_email(text),
        phone=_extract_phone(text),
        skills=extract_skills(text),
        education=_extract_education(sections),
        experience_years=_extract_experience_years(text, sections),
        raw_text=text,
    )


def _extract_email(text: str) -> str | None:
    match = EMAIL_RE.search(text)
    return match.group(0) if match else None


def _extract_phone(text: str) -> str | None:
    for candidate in PHONE_RE.finditer(text):
        raw = candidate.group(0).strip()
        digits = re.sub(r"\D", "", raw)
        if 9 <= len(digits) <= 13:
            return re.sub(r"\s+", " ", raw)
    return None


def _extract_name(text: str) -> str | None:
    lines = [ln.strip() for ln in text.split("\n") if ln.strip()]

    nlp = _nlp()
    for line in lines[:5]:
        if "@" in line or any(ch.isdigit() for ch in line):
            continue
        doc = nlp(line)
        for ent in doc.ents:
            if ent.label_ == "PERSON" and 1 < len(ent.text.split()) <= 4:
                return ent.text.strip()

    # Fallback: first line that looks like "First Last" with no digits/@/section header.
    for line in lines[:5]:
        lower = line.lower()
        if "@" in line or any(ch.isdigit() for ch in line):
            continue
        if any(h in lower for h in SECTION_HEADERS):
            continue
        words = line.split()
        if 1 < len(words) <= 4 and all(w[0].isupper() for w in words if w[0].isalpha()):
            return line
    return None


def _match_section_header(line: str) -> str | None:
    """Match a line that is itself a section header, including combined
    headers like "Certifications & Achievements" or "Skills / Tools" where
    every part names a known section."""
    stripped = line.strip().rstrip(":").strip()
    if not stripped or len(stripped) > 60:
        return None
    parts = [p.strip().lower() for p in _HEADER_SPLIT_RE.split(stripped) if p.strip()]
    if parts and all(p in _SECTION_HEADER_SET for p in parts):
        return parts[0]
    return None


def _split_sections(text: str) -> dict[str, str]:
    """Split resume text into {section_name: body} using common headers."""
    lines = text.split("\n")
    sections: dict[str, list[str]] = {}
    current = "header"
    sections[current] = []

    for line in lines:
        matched_header = _match_section_header(line)
        if matched_header:
            current = matched_header
            sections.setdefault(current, [])
            continue
        sections.setdefault(current, []).append(line)

    return {name: "\n".join(body).strip() for name, body in sections.items()}


def _extract_education(sections: dict[str, str]) -> list[str]:
    body = sections.get("education", "")
    if not body:
        return []

    # Some PDFs collapse an entire block (education, then certifications,
    # then achievements) onto one line with no real line breaks. If another
    # section's header word shows up embedded in the middle of it, cut the
    # education text off there instead of keeping everything that follows.
    inline_header = _INLINE_HEADER_RE.search(body)
    if inline_header:
        body = body[: inline_header.start()]

    lines = [ln.strip("•-* \t,") for ln in body.split("\n") if ln.strip()]
    return [ln for ln in lines if ln]


def _extract_experience_years(text: str, sections: dict[str, str]) -> float | None:
    explicit = YEARS_EXPERIENCE_RE.search(text)
    if explicit:
        return float(explicit.group(1))

    exp_body = sections.get("experience") or sections.get("work experience") or sections.get(
        "employment history"
    )
    if not exp_body:
        return None

    total_months = 0
    today = date.today()
    for match in DATE_RANGE_RE.finditer(exp_body):
        start = _parse_year_month(match.group("start"))
        end_raw = match.group("end").lower()
        end = (today.year, today.month) if end_raw in ("present", "current") else _parse_year_month(
            match.group("end")
        )
        if start and end:
            months = (end[0] - start[0]) * 12 + (end[1] - start[1])
            if months > 0:
                total_months += months

    if total_months == 0:
        return None
    return round(total_months / 12, 1)


_MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}


def _parse_year_month(value: str) -> tuple[int, int] | None:
    value = value.strip().lower()
    year_match = re.search(r"\d{4}", value)
    if not year_match:
        return None
    year = int(year_match.group(0))
    month = 1
    month_match = re.match(r"([a-z]{3})", value)
    if month_match and month_match.group(1) in _MONTHS:
        month = _MONTHS[month_match.group(1)]
    return year, month
