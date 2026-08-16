"""Shared Pydantic schemas used across the chatbot, parsing and matching layers."""
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class JobRole(BaseModel):
    id: str
    title: str
    description: str
    required_skills: list[str]
    preferred_skills: list[str] = Field(default_factory=list)
    min_experience_years: float
    qualifications: list[str]


class ParsedResume(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    skills: list[str] = Field(default_factory=list)
    education: list[str] = Field(default_factory=list)
    experience_years: Optional[float] = None
    raw_text: str = ""


class MatchResult(BaseModel):
    role_id: str
    role_title: str
    qualified: bool
    confidence: float  # 0-100
    matched_skills: list[str]
    missing_skills: list[str]
    skill_score: float
    experience_score: float
    education_score: float
    notes: list[str] = Field(default_factory=list)


class ChatMessage(BaseModel):
    sender: str  # "bot" | "user"
    text: str
    type: str = "text"  # text | role_options | resume_prompt | confirm | summary
    payload: Optional[dict] = None


class ChatRequest(BaseModel):
    session_id: str
    message: str


class ChatResponse(BaseModel):
    session_id: str
    messages: list[ChatMessage]
    state: str
    awaiting: Optional[str] = None
