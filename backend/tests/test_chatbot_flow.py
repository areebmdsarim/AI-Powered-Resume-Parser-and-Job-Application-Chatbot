from pathlib import Path

from app.chatbot import engine, session as session_store

SAMPLES = Path(__file__).parent / "sample_resumes"


def test_full_happy_path_qualifies_and_completes():
    session = session_store.create_session()
    msgs = engine.start_session(session)
    assert session.state == "AWAITING_APPLY_CONFIRM"
    assert "apply" in msgs[0].text.lower()

    msgs = engine.handle_message(session, "yes")
    assert session.state == "AWAITING_ROLE_SELECTION"
    assert any(m.type == "role_options" for m in msgs)

    msgs = engine.handle_message(session, "I'd like the developer role")
    assert session.state == "AWAITING_RESUME_UPLOAD"
    assert session.selected_role_id == "developer"

    content = (SAMPLES / "john_doe.txt").read_bytes()
    msgs = engine.handle_resume_upload(session, "john_doe.txt", content)
    assert session.state == "AWAITING_CONTACT_CONFIRM"
    assert session.match_result is not None
    assert session.match_result.qualified is True
    assert any(m.type == "confirm" for m in msgs)

    msgs = engine.handle_message(session, "yes please")
    assert session.state == "COMPLETE"
    assert "thanks" in msgs[0].text.lower() or "good luck" in msgs[0].text.lower()


def test_unqualified_resume_offers_another_role():
    session = session_store.create_session()
    engine.start_session(session)
    engine.handle_message(session, "yes")
    engine.handle_message(session, "developer")

    content = (SAMPLES / "fresh_grad.txt").read_bytes()
    msgs = engine.handle_resume_upload(session, "fresh_grad.txt", content)
    assert session.state == "NOT_QUALIFIED_CHOICE"
    assert session.match_result.qualified is False
    assert any("different role" in m.text.lower() for m in msgs)


def test_declining_to_apply_ends_conversation():
    session = session_store.create_session()
    engine.start_session(session)
    msgs = engine.handle_message(session, "no thanks")
    assert session.state == "ENDED"
    assert "no problem" in msgs[0].text.lower()


def test_premature_upload_recovers_into_role_selection():
    """Uploading via the paperclip button before confirming/picking a role
    should still leave the conversation in a state where the next role pick
    is correctly routed (regression: state used to stay AWAITING_APPLY_CONFIRM,
    causing the following role click to be misinterpreted as a yes/no)."""
    session = session_store.create_session()
    engine.start_session(session)

    content = (SAMPLES / "fresh_grad.txt").read_bytes()
    msgs = engine.handle_resume_upload(session, "fresh_grad.txt", content)
    assert session.state == "AWAITING_ROLE_SELECTION"
    assert any(m.type == "role_options" for m in msgs)

    msgs = engine.handle_message(session, "developer")
    assert session.state == "AWAITING_RESUME_UPLOAD"
    assert session.selected_role_id == "developer"


def test_ambiguous_role_reprompts_without_advancing_state():
    session = session_store.create_session()
    engine.start_session(session)
    engine.handle_message(session, "yes")
    msgs = engine.handle_message(session, "asdfghjkl")
    assert session.state == "AWAITING_ROLE_SELECTION"
    assert any(m.type == "role_options" for m in msgs)
