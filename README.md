# JobBot: AI-Powered Resume Parser and Job Application Chatbot

A conversational chatbot that greets a candidate, walks them through picking an open
role, parses their uploaded resume (PDF/TXT), scores it against the role's
requirements, and confirms next steps through natural chat instead of a form.

Built for **Assignment 101: AI-Powered Resume Parser and Job Application Chatbot**.

![Role selection in the chat UI](docs/screenshots/role-selection.png)

## Stack

| Layer      | Choice |
|------------|--------|
| Backend    | Python 3.13, FastAPI |
| Chatbot    | Custom finite-state engine, `rapidfuzz` fuzzy intent matching (no hosted Rasa/Dialogflow server required) |
| Parsing    | `pdfplumber` / `PyMuPDF` for text extraction, `spaCy` (`en_core_web_sm`) NER plus regex/section heuristics for field extraction |
| Frontend   | React 19, TypeScript, Vite, Tailwind CSS v4, Framer Motion |
| Tests      | `pytest` (backend, 11 tests covering parsing, matching, and the full chat flow) |

Everything runs fully locally. No external API keys, no network calls for parsing
or chatbot logic.

## Architecture

```mermaid
flowchart LR
    subgraph Frontend [React + Vite]
        UI[Chat UI]
    end

    subgraph Backend [FastAPI]
        API[/api/chat/* routes/]
        Engine[Chatbot FSM Engine]
        Intents[Intent Detection\nrapidfuzz]
        Extractor[Text Extractor\npdfplumber / PyMuPDF]
        Parser[Resume Parser\nspaCy NER + regex]
        Matcher[Role Matcher\nweighted scoring]
        Roles[(Job Role Catalogue)]
        Session[(In-memory Session Store)]
    end

    UI <-->|HTTP/JSON| API
    API --> Engine
    Engine --> Intents
    Engine --> Session
    API -->|multipart upload| Extractor --> Parser --> Matcher
    Matcher --> Roles
    Engine --> Matcher
```

### NLP / parsing pipeline

```mermaid
flowchart TD
    A[Uploaded file: .pdf / .txt] --> B{File type}
    B -->|.pdf| C[pdfplumber text extraction]
    C -->|empty result| D[PyMuPDF fallback]
    B -->|.txt| E[Decode UTF-8]
    C --> F[Raw text]
    D --> F
    E --> F
    F --> G[Section splitter\nEducation / Experience / Skills headers]
    F --> H[Regex: email, phone, years-of-experience]
    F --> I[spaCy NER on header lines\nPERSON entity to name]
    F --> J[Skill vocabulary scan\nalias normalization]
    G --> K[ParsedResume]
    H --> K
    I --> K
    J --> K
    K --> L[Weighted matcher vs selected JobRole]
    L --> M[MatchResult: confidence %, matched/missing skills, qualified bool]
```

## Chatbot conversation flow

Each row is a state the session can be in. "Says" is what moves it to the next one.

| State | Bot is waiting for | User says | Goes to |
|---|---|---|---|
| `AWAITING_APPLY_CONFIRM` | yes/no on applying | yes | `AWAITING_ROLE_SELECTION` |
| | | no | `ENDED` |
| `AWAITING_ROLE_SELECTION` | a role pick | role name | `AWAITING_RESUME_UPLOAD` |
| `AWAITING_RESUME_UPLOAD` | a resume file | *(upload)* | parsed and scored against the role |
| after scoring | n/a | qualified (60%+ confidence, skill floor met) | `AWAITING_CONTACT_CONFIRM` |
| | | not qualified | `NOT_QUALIFIED_CHOICE` |
| `NOT_QUALIFIED_CHOICE` | try another role? | yes | `AWAITING_ROLE_SELECTION` |
| | | no | `ENDED` |
| `AWAITING_CONTACT_CONFIRM` | ok to reach out? | yes/no | `COMPLETE` |
| `COMPLETE` / `ENDED` | nothing (terminal) | "restart" | `AWAITING_APPLY_CONFIRM` |

`handle_message` and `handle_resume_upload` in
[`backend/app/chatbot/engine.py`](backend/app/chatbot/engine.py) drive every state
transition. Yes/no and role-name intents resolve against keyword sets first, then
fall back to `rapidfuzz` fuzzy matching
(`backend/app/chatbot/intents.py`). "Yeah sure", "nah not now", and "the dev role"
all resolve correctly without a training corpus.

## Qualification / matching logic

Implemented in [`backend/app/matching/matcher.py`](backend/app/matching/matcher.py).
Each resume is scored against a role on three weighted axes:

| Signal      | Weight | How it's computed |
|-------------|--------|--------------------|
| Skills      | 60%    | `matched required skills / total required skills`, plus a small bonus for preferred skills |
| Experience  | 25%    | `min(candidate years / role minimum years, 1.0)` |
| Education   | 15%    | 1.0 if any role qualification keyword appears in the resume's education section, else 0.3 |

A candidate is qualified when the weighted confidence clears 60% and covers at
least 40% of the role's required skills. The skill floor stops a
long-experience-but-wrong-stack resume from qualifying on experience alone.

This is also the confidence-scoring bonus feature: every match returns a 0-100%
confidence score, not just a pass/fail flag.

## Job roles

Four roles ship out of the box (the assignment asks for at least 3):
**Software Developer**, **Software Tester (QA)**, **Data Analyst**, and
**Data Scientist**. Each has required/preferred skills, minimum experience, and
qualification keywords. See
[`backend/app/matching/roles.py`](backend/app/matching/roles.py).

## Running it

### Backend

```bash
cd backend
python -m venv venv
source venv/Scripts/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev   # http://localhost:5173
```

The frontend expects the API at `http://localhost:8000`. Override with
`VITE_API_URL`.

### Tests

```bash
cd backend
source venv/Scripts/activate
python -m pytest tests/ -v
```

11 tests cover resume field extraction (name, email, phone, skills, education,
experience), role matching (qualified, unqualified, ranking), and the full chatbot
conversation state machine (happy path, decline, ambiguous input, unqualified
re-routing, and a premature-upload edge case).

## API reference

| Method | Path                     | Purpose |
|--------|--------------------------|---------|
| POST   | `/api/chat/start`        | Create a session, returns the opening greeting |
| POST   | `/api/chat/message`      | Send a text message, returns bot reply and new state |
| POST   | `/api/chat/upload-resume?session_id=` | Multipart resume upload, returns parsed and matched result |
| GET    | `/api/roles`             | List the job role catalogue |
| GET    | `/health`                | Liveness check |

Interactive docs at `http://localhost:8000/docs` (FastAPI's built-in Swagger UI).

## Design decisions and challenges

- **No hosted chatbot framework (Rasa/Dialogflow).** Both need a separately hosted
  NLU server and training data. A hand-rolled finite-state machine with fuzzy
  intent matching covers the assignment's flow deterministically, ships with zero
  external dependencies, and is fully unit-testable.
- **Local-only NLP, no LLM.** Chosen to avoid API-key management and external
  network calls (see bonus section below). `spaCy`'s small English model plus
  targeted regex/section heuristics is enough for structured resume fields.
- **Experience-year extraction** first looks for an explicit "X years of
  experience" phrase. If that's missing, it falls back to summing date ranges
  (for example "Jan 2021 - Present") found under an Experience section header.
- **Section splitting** uses a fixed header vocabulary (Education, Experience,
  Skills, and so on) rather than layout or typography cues, since PDF text
  extraction loses most formatting signals. This is the main accuracy limitation:
  resumes with unconventional headers may not split cleanly.
- **Premature-upload edge case.** A user can click the attach button at any point
  in the conversation, before confirming intent or picking a role. The engine
  recovers into `AWAITING_ROLE_SELECTION` instead of getting stuck (see
  `test_premature_upload_recovers_into_role_selection`).

## Bonus features

| Feature | Status |
|---|---|
| Confidence scoring for resume-to-job matching | Implemented. 0-100% per role, all axes reported. |
| LLM-based resume parsing | Not implemented. Scoped out to keep the pipeline fully local and offline (see Design decisions). |
| Multilingual resume parsing | Not implemented. |
