from __future__ import annotations

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.chatbot import engine, session as session_store
from app.matching.roles import JOB_ROLES
from app.models import ChatRequest, ChatResponse

router = APIRouter(prefix="/api")

MAX_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MB


@router.get("/roles")
def list_roles():
    return JOB_ROLES


@router.post("/chat/start", response_model=ChatResponse)
def start_chat():
    session = session_store.create_session()
    messages = engine.start_session(session)
    return ChatResponse(session_id=session.id, messages=messages, state=session.state)


@router.post("/chat/message", response_model=ChatResponse)
def send_message(req: ChatRequest):
    session = session_store.get_session(req.session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Unknown session_id. Start a new session first.")

    messages = engine.handle_message(session, req.message)
    return ChatResponse(session_id=session.id, messages=messages, state=session.state)


@router.post("/chat/upload-resume", response_model=ChatResponse)
async def upload_resume(session_id: str, file: UploadFile = File(...)):
    session = session_store.get_session(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Unknown session_id. Start a new session first.")

    content = await file.read()
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File too large (max 5 MB).")

    messages = engine.handle_resume_upload(session, file.filename or "resume", content)
    return ChatResponse(session_id=session.id, messages=messages, state=session.state)
