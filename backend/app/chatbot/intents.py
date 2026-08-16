"""Lightweight, dependency-free-ish intent detection for the chatbot.

Rather than a heavyweight framework (Rasa/Dialogflow need a hosted server
and training data), user input is classified with keyword sets plus
``rapidfuzz`` fuzzy matching so typos and rephrasing ("yeah sure", "nah not
now", "the dev one") still resolve correctly.
"""
from __future__ import annotations

from rapidfuzz import fuzz, process

from app.models import JobRole

YES_WORDS = [
    "yes", "yeah", "yep", "yup", "sure", "ok", "okay", "of course",
    "definitely", "please", "affirmative", "correct", "right", "go ahead",
    "i do", "i want to", "y",
]
NO_WORDS = [
    "no", "nope", "nah", "not now", "not really", "negative", "n",
    "no thanks", "not interested", "cancel", "stop",
]

ROLE_ALIASES: dict[str, list[str]] = {
    "developer": ["developer", "dev", "software developer", "swe", "engineer", "programmer"],
    "tester": ["tester", "qa", "quality assurance", "test", "sdet"],
    "data_analyst": ["data analyst", "analyst", "data analytics"],
    "data_scientist": ["data scientist", "scientist", "ml engineer", "machine learning"],
}


def detect_yes_no(text: str) -> bool | None:
    normalized = text.strip().lower()
    if not normalized:
        return None

    for word in NO_WORDS:
        if word in normalized:
            return False
    for word in YES_WORDS:
        if word in normalized:
            return True

    yes_score = process.extractOne(normalized, YES_WORDS, scorer=fuzz.WRatio)
    no_score = process.extractOne(normalized, NO_WORDS, scorer=fuzz.WRatio)
    best_yes = yes_score[1] if yes_score else 0
    best_no = no_score[1] if no_score else 0

    if max(best_yes, best_no) < 70:
        return None
    return best_yes >= best_no


def detect_role(text: str, roles: list[JobRole]) -> JobRole | None:
    normalized = text.strip().lower()
    if not normalized:
        return None

    for role in roles:
        for alias in ROLE_ALIASES.get(role.id, [role.title.lower()]):
            if alias in normalized:
                return role

    choices = {
        alias: role
        for role in roles
        for alias in ROLE_ALIASES.get(role.id, [role.title.lower()])
    }
    match = process.extractOne(normalized, list(choices.keys()), scorer=fuzz.WRatio)
    if match and match[1] >= 65:
        return choices[match[0]]
    return None


def wants_to_restart(text: str) -> bool:
    normalized = text.strip().lower()
    return any(w in normalized for w in ["restart", "start over", "another role", "try again"])
