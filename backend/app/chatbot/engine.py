"""Finite-state conversation engine driving the job-application chatbot.

States
------
AWAITING_APPLY_CONFIRM  -> greeted, waiting for yes/no on "want to apply?"
AWAITING_ROLE_SELECTION -> role list shown, waiting for a role pick
AWAITING_RESUME_UPLOAD  -> role picked, waiting for a resume file
NOT_QUALIFIED_CHOICE    -> resume didn't clear the bar, offer another role
AWAITING_CONTACT_CONFIRM-> qualified, waiting for reach-out confirmation
ENDED / COMPLETE        -> terminal states; a restart intent reopens the flow
"""
from __future__ import annotations

from app.chatbot.intents import detect_role, detect_yes_no, wants_to_restart
from app.chatbot.session import Session
from app.matching.matcher import match_resume_to_role
from app.matching.roles import JOB_ROLES, ROLES_BY_ID
from app.models import ChatMessage
from app.parsing.extractor import UnsupportedFileError, extract_text
from app.parsing.parser import parse_resume

GREETING_TEXT = (
    "Hi there! \U0001F44B I'm JobBot, your virtual recruiting assistant. "
    "Are you looking to apply for a job today?"
)


def _bot(text: str, type_: str = "text", payload: dict | None = None) -> ChatMessage:
    return ChatMessage(sender="bot", text=text, type=type_, payload=payload)


def _role_options_message(prompt: str, roles: list = JOB_ROLES) -> ChatMessage:
    return _bot(
        prompt,
        type_="role_options",
        payload={
            "roles": [
                {
                    "id": r.id,
                    "title": r.title,
                    "description": r.description,
                    "required_skills": r.required_skills,
                    "preferred_skills": r.preferred_skills,
                    "min_experience_years": r.min_experience_years,
                    "qualifications": r.qualifications,
                }
                for r in roles
            ]
        },
    )


def start_session(session: Session) -> list[ChatMessage]:
    session.state = "AWAITING_APPLY_CONFIRM"
    return [_bot(GREETING_TEXT)]


def _reset_for_restart(session: Session) -> None:
    session.state = "AWAITING_APPLY_CONFIRM"
    session.selected_role_id = None
    session.resume = None
    session.match_result = None
    session.attempted_role_ids = set()


def handle_message(session: Session, text: str) -> list[ChatMessage]:
    state = session.state

    if state == "AWAITING_APPLY_CONFIRM":
        return _handle_apply_confirm(session, text)
    if state == "AWAITING_ROLE_SELECTION":
        return _handle_role_selection(session, text)
    if state == "AWAITING_RESUME_UPLOAD":
        return _handle_awaiting_resume(session, text)
    if state == "NOT_QUALIFIED_CHOICE":
        return _handle_not_qualified_choice(session, text)
    if state == "AWAITING_CONTACT_CONFIRM":
        return _handle_contact_confirm(session, text)
    if state in ("ENDED", "COMPLETE"):
        return _handle_terminal(session, text)

    # Shouldn't happen, but fail safe into a fresh greeting.
    return start_session(session)


def _handle_apply_confirm(session: Session, text: str) -> list[ChatMessage]:
    yn = detect_yes_no(text)
    if yn is True:
        session.state = "AWAITING_ROLE_SELECTION"
        return [
            _bot("Great! Here are our open roles right now. Which one interests you?"),
            _role_options_message("Pick a role to see full requirements.", JOB_ROLES),
        ]
    if yn is False:
        session.state = "ENDED"
        return [_bot("No problem at all! Come back anytime you're ready to apply. \U0001F44B")]
    return [_bot("Just to confirm: would you like to apply for a job? (yes/no)")]


def _handle_role_selection(session: Session, text: str) -> list[ChatMessage]:
    role = detect_role(text, JOB_ROLES)
    if role is None:
        return [
            _role_options_message(
                "I didn't quite catch that. Please choose one of these roles by name:",
                JOB_ROLES,
            )
        ]

    session.selected_role_id = role.id
    session.state = "AWAITING_RESUME_UPLOAD"
    skills_preview = ", ".join(role.required_skills[:5])
    return [
        _bot(
            f"Great choice, {role.title}! Key skills we look for: {skills_preview}, "
            f"and around {role.min_experience_years}+ years of experience."
        ),
        _bot(
            "Please upload your resume (PDF or .txt) so I can check your fit for this role.",
            type_="resume_prompt",
            payload={"role_id": role.id},
        ),
    ]


def _handle_awaiting_resume(session: Session, text: str) -> list[ChatMessage]:
    if wants_to_restart(text):
        return _handle_role_selection(session, text)
    return [
        _bot(
            "Whenever you're ready, use the upload button to attach your resume "
            "(PDF or .txt) and I'll take it from there."
        )
    ]


def handle_resume_upload(session: Session, filename: str, content: bytes) -> list[ChatMessage]:
    if session.state != "AWAITING_RESUME_UPLOAD" or not session.selected_role_id:
        session.state = "AWAITING_ROLE_SELECTION"
        return [
            _bot("Let's pick a role first before uploading your resume."),
            _role_options_message("Which role would you like to apply for?", JOB_ROLES),
        ]

    try:
        text = extract_text(filename, content)
    except UnsupportedFileError as exc:
        return [_bot(str(exc))]

    if not text.strip():
        return [
            _bot(
                "I couldn't read any text from that file. It might be a scanned "
                "image PDF. Please upload a text-based PDF or a .txt resume."
            )
        ]

    resume = parse_resume(text)
    session.resume = resume

    role = ROLES_BY_ID[session.selected_role_id]
    match = match_resume_to_role(resume, role)
    session.match_result = match
    session.attempted_role_ids.add(role.id)

    if match.qualified:
        session.state = "AWAITING_CONTACT_CONFIRM"
        contact = resume.phone or resume.email or "the details on your resume"
        name = resume.name or "there"
        return [
            _bot(
                f"Nice work, {name}! You're a {match.confidence}% match for {role.title}.",
                type_="summary",
                payload={"resume": resume.model_dump(), "match": match.model_dump()},
            ),
            _bot(
                f"We found your name is {resume.name or 'not specified'}, and your "
                f"contact is {contact}. Can we reach out to you there?",
                type_="confirm",
            ),
        ]

    session.state = "NOT_QUALIFIED_CHOICE"
    missing = ", ".join(match.missing_skills) if match.missing_skills else "a few key areas"
    remaining_roles = [r for r in JOB_ROLES if r.id not in session.attempted_role_ids]
    if not remaining_roles:
        session.state = "ENDED"
        return [
            _bot(
                f"Thanks for applying! Based on your resume, you're currently a "
                f"{match.confidence}% match for {role.title}. Mainly missing: {missing}. "
                "You've now seen all our open roles. We'll keep your resume on file!",
                type_="summary",
                payload={"resume": resume.model_dump(), "match": match.model_dump()},
            )
        ]
    return [
        _bot(
            f"Thanks for sharing that! You're currently a {match.confidence}% match for "
            f"{role.title}. Mainly missing: {missing}.",
            type_="summary",
            payload={"resume": resume.model_dump(), "match": match.model_dump()},
        ),
        _bot("Would you like to try applying for a different role instead?"),
    ]


def _handle_not_qualified_choice(session: Session, text: str) -> list[ChatMessage]:
    yn = detect_yes_no(text)
    if yn is True:
        remaining = [r for r in JOB_ROLES if r.id not in session.attempted_role_ids]
        session.state = "AWAITING_ROLE_SELECTION"
        return [_role_options_message("Sure thing. Here are the remaining roles:", remaining)]
    if yn is False:
        session.state = "ENDED"
        return [_bot("Understood. Thanks for your time today! Feel free to come back anytime.")]
    return [_bot("Would you like to try a different role? (yes/no)")]


def _handle_contact_confirm(session: Session, text: str) -> list[ChatMessage]:
    yn = detect_yes_no(text)
    if yn is True:
        session.state = "COMPLETE"
        name = (session.resume.name if session.resume else None) or "there"
        return [
            _bot(
                f"Perfect, {name}! Your application is complete and our recruiting "
                "team will reach out soon. Thanks for applying, and good luck! \U0001F389"
            )
        ]
    if yn is False:
        session.state = "COMPLETE"
        return [
            _bot(
                "No problem. Your application is still recorded. Feel free to reach "
                "out to us directly whenever suits you. Thanks for applying!"
            )
        ]
    return [_bot("Just to confirm, can we reach out to you using those details? (yes/no)")]


def _handle_terminal(session: Session, text: str) -> list[ChatMessage]:
    if wants_to_restart(text) or detect_yes_no(text) is True:
        _reset_for_restart(session)
        return start_session(session)
    return [
        _bot(
            "This conversation has ended. Type \"restart\" anytime if you'd like to "
            "apply for another role."
        )
    ]
