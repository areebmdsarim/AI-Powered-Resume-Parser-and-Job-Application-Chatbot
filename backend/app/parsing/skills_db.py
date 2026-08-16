"""Canonical skill vocabulary used for extraction and matching.

A resume is scanned for occurrences of these (case-insensitive, word-boundary
aware) phrases. ``ALIASES`` normalizes common abbreviations to the canonical
form so "JS" and "javascript" collapse to a single skill.
"""
from __future__ import annotations

import re

KNOWN_SKILLS: list[str] = [
    "python", "java", "javascript", "typescript", "c++", "c#", "sql",
    "nosql", "git", "docker", "kubernetes", "aws", "azure", "gcp",
    "rest api", "graphql", "data structures", "algorithms", "react",
    "angular", "vue", "node.js", "django", "flask", "fastapi", "spring",
    "manual testing", "automation testing", "selenium", "test case design",
    "bug tracking", "jira", "postman", "api testing", "cypress",
    "excel", "data visualization", "statistics", "tableau", "power bi",
    "pandas", "numpy", "r", "power query", "machine learning",
    "deep learning", "scikit-learn", "tensorflow", "pytorch", "nlp",
    "html", "css", "linux", "agile", "scrum", "ci/cd",
]

ALIASES: dict[str, str] = {
    "js": "javascript",
    "ts": "typescript",
    "reactjs": "react",
    "react.js": "react",
    "nodejs": "node.js",
    "node": "node.js",
    "ml": "machine learning",
    "dl": "deep learning",
    "sklearn": "scikit-learn",
    "tf": "tensorflow",
    "qa": "manual testing",
    "power-bi": "power bi",
    "powerbi": "power bi",
    "restapi": "rest api",
    "rest-api": "rest api",
    "cplusplus": "c++",
    "csharp": "c#",
}

_ALL_TERMS = sorted(set(KNOWN_SKILLS) | set(ALIASES), key=len, reverse=True)


def _pattern_for(term: str) -> re.Pattern:
    escaped = re.escape(term)
    return re.compile(rf"(?<![\w+#.]){escaped}(?![\w+#.])", re.IGNORECASE)


_TERM_PATTERNS = {term: _pattern_for(term) for term in _ALL_TERMS}


def extract_skills(text: str) -> list[str]:
    """Return the sorted set of canonical skills found in ``text``."""
    found: set[str] = set()
    for term, pattern in _TERM_PATTERNS.items():
        if pattern.search(text):
            found.add(ALIASES.get(term, term))
    return sorted(found)
