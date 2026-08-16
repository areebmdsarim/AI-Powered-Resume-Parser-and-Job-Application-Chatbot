"""In-memory session store.

No persistence layer is required by the assignment scope, so sessions live
in a process-wide dict keyed by session_id. Fine for a single-instance demo
deployment; would move to Redis for multi-worker production use.
"""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import Optional

from app.models import MatchResult, ParsedResume


@dataclass
class Session:
    id: str
    state: str = "GREETING"
    selected_role_id: Optional[str] = None
    resume: Optional[ParsedResume] = None
    match_result: Optional[MatchResult] = None
    attempted_role_ids: set[str] = field(default_factory=set)


_SESSIONS: dict[str, Session] = {}


def create_session() -> Session:
    session = Session(id=str(uuid.uuid4()))
    _SESSIONS[session.id] = session
    return session


def get_session(session_id: str) -> Session | None:
    return _SESSIONS.get(session_id)


def get_or_create(session_id: str | None) -> Session:
    if session_id and session_id in _SESSIONS:
        return _SESSIONS[session_id]
    return create_session()
