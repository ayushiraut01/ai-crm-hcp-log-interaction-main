# AI-First CRM — HCP Module: Log Interaction Screen

An end-to-end implementation of the **Log HCP Interaction** screen for an AI-first
pharmaceutical CRM. Field representatives can log interactions with Healthcare
Professionals (HCPs) either through a **structured form** or a **conversational
chat interface** powered by a **LangGraph** agent running on **Groq** LLMs.

---

## 1. Architecture

```
┌──────────────────────────┐        REST / JSON        ┌───────────────────────────┐
│   React + Redux (SPA)    │ ─────────────────────────▶ │   FastAPI backend         │
│                           │                            │                           │
│  • InteractionForm.jsx    │ ◀───────────────────────── │  /api/interactions  (CRUD)│
│    (structured form)      │        interaction         │  /api/hcp/search          │
│  • ChatAssistant.jsx      │        JSON payloads        │  /api/chat  ─┐            │
│    (conversational panel) │                            │              │            │
└──────────────────────────┘                            │        ┌─────▼─────┐      │
                                                          │        │ LangGraph │      │
                                                          │        │  Agent    │      │
                                                          │        │ (ReAct)   │      │
                                                          │        └─────┬─────┘      │
                                                          │   tool calls │             │
                                                          │  ┌───────────▼──────────┐ │
                                                          │  │ log_interaction        │ │
                                                          │  │ edit_interaction       │ │
                                                          │  │ search_hcp             │ │
                                                          │  │ summarize_voice_note   │ │
                                                          │  │ analyze_sentiment      │ │
                                                          │  │ suggest_followups      │ │
                                                          │  └───────────┬──────────┘ │
                                                          │              │             │
                                                          │        ┌─────▼─────┐      │
                                                          │        │ SQLAlchemy│      │
                                                          │        │  models   │      │
                                                          │        └─────┬─────┘      │
                                                          └──────────────┼─────────────┘
                                                                          ▼
                                                              MySQL / PostgreSQL
```

**Tech stack (as required by the assignment):**

| Layer      | Choice                                              |
|------------|------------------------------------------------------|
| Frontend   | React + Redux Toolkit, Google **Inter** font          |
| Backend    | Python + FastAPI                                     |
| AI Agent   | **LangGraph** (ReAct-style StateGraph)                |
| LLMs       | **Groq** — `gemma2-9b-it` (primary), `llama-3.3-70b-versatile` (fallback/larger-context) |
| Database   | MySQL / PostgreSQL (SQLAlchemy ORM, works with either) |

---

## 2. Role of the LangGraph agent

The agent is the brain behind the right-hand **AI Assistant** chat panel. Instead of
manually filling every form field, a rep can type (or paste a transcribed voice note)
something like:

> "Met Dr. Smith, discussed Product X efficacy, positive sentiment, shared brochure"

The agent then:

1. **Reasons** about intent — is this a new interaction, an edit to an existing one,
   an HCP lookup, or a general question?
2. **Calls the right tool(s)** to act on the CRM database.
3. Uses the Groq LLM both for **tool selection** (function calling) and, inside tools
   like `log_interaction`, for **entity extraction / summarization** from free text.
4. **Responds conversationally** and returns the structured interaction record so the
   frontend can hydrate/update the structured form fields in real time — keeping the
   form and the chat in sync.

It is implemented as a standard **LangGraph ReAct loop**:

```
START → agent(LLM + bound tools) → tools_condition
                 ▲                        │
                 │        tool_calls?      │ yes → tools (ToolNode) ─┐
                 │                        │no → END                 │
                 └────────────────────────┴─────────────────────────┘
```

Per-session conversational memory is handled with LangGraph's `MemorySaver`
checkpointer, keyed by `session_id` (passed as the `thread_id`), so the agent
remembers e.g. the `interaction_id` it just logged when the rep follows up with
"actually change the sentiment to positive."

---

## 3. The 5 (+1) LangGraph tools

| # | Tool | Purpose |
|---|------|---------|
| 1 | **`log_interaction`** *(mandatory)* | Creates a new interaction record. If given `raw_text` from the chat, it uses the LLM to extract HCP name, interaction type, attendees, topics, sentiment, materials, samples, outcomes and follow-ups — then persists everything via SQLAlchemy. |
| 2 | **`edit_interaction`** *(mandatory)* | Modifies an already-logged interaction. Only the fields the rep mentions are updated; everything else is left untouched. |
| 3 | `search_hcp` | Looks up / disambiguates an HCP by (partial) name or hospital, e.g. when "Dr. Smith" could mean multiple people. |
| 4 | `summarize_voice_note` | Turns a raw voice-note transcript into concise "Topics Discussed" bullet points (maps to the **Summarize from Voice Note (Requires Consent)** button in the UI). |
| 5 | `analyze_sentiment` | Infers the HCP's Positive / Neutral / Negative sentiment from free text when it isn't stated explicitly. |
| 6 | `suggest_followups` | Generates 2–4 short "AI Suggested Follow-ups" (e.g. *"Schedule follow-up meeting in 2 weeks"*) based on the logged topics/outcomes — matches the AI Suggested Follow-ups panel in the screenshot. |

All tool source lives in [`backend/app/agent/tools.py`](backend/app/agent/tools.py).
The graph wiring lives in [`backend/app/agent/graph.py`](backend/app/agent/graph.py).

---

## 4. Project structure

```
ai-crm-hcp/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app, CORS, startup DB init
│   │   ├── config.py            # env-driven settings
│   │   ├── database.py          # SQLAlchemy engine/session
│   │   ├── models.py            # HCP, Interaction, Material, Sample, ChatMessage
│   │   ├── schemas.py           # Pydantic request/response models
│   │   ├── crud.py              # DB access layer
│   │   ├── routers/
│   │   │   ├── interactions.py  # structured-form CRUD REST endpoints
│   │   │   ├── hcp.py           # HCP search/autocomplete
│   │   │   └── chat.py          # invokes the LangGraph agent
│   │   └── agent/
│   │       ├── state.py         # LangGraph AgentState
│   │       ├── llm.py           # Groq (gemma2-9b-it + fallback) setup
│   │       ├── tools.py         # the 6 tools described above
│   │       └── graph.py         # StateGraph wiring (ReAct loop)
│   ├── requirements.txt
│   ├── seed_data.py             # optional demo HCP seed data
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── LogInteractionScreen.jsx
│   │   │   ├── InteractionForm.jsx     # structured form (left panel)
│   │   │   ├── ChatAssistant.jsx       # AI chat panel (right panel)
│   │   │   ├── SentimentSelector.jsx
│   │   │   ├── MaterialsSection.jsx
│   │   │   └── FollowUpSection.jsx
│   │   ├── store/
│   │   │   ├── store.js
│   │   │   ├── interactionSlice.js     # Redux Toolkit slice + thunks
│   │   │   └── chatSlice.js
│   │   ├── api/api.js                  # axios client
│   │   ├── App.js / App.css / index.js / index.css
│   ├── public/index.html               # loads Google "Inter" font
│   ├── package.json
│   └── .env.example
├── docker-compose.yml                  # local Postgres for quick start
└── .gitignore
```

---

## 5. How to run it

### 5.1 Database (Postgres via Docker — fastest path)

```bash
docker compose up -d
```
This starts Postgres on `localhost:5432` with db `hcp_crm` / user `postgres` / pass `postgres`
(matching `backend/.env.example`). MySQL works too — just point `DATABASE_URL` at it
(a MySQL connection-string example is included in `.env.example`).

### 5.2 Backend

```bash
cd backend
python -m venv venv && source venv/bin/activate     # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# edit .env and set GROQ_API_KEY (create one at https://console.groq.com)
python seed_data.py        # optional: seeds 3 demo HCPs for autocomplete
uvicorn app.main:app --reload --port 8000
```
Backend now runs at `http://localhost:8000` (interactive docs at `/docs`). Tables are
auto-created on startup via `Base.metadata.create_all`.

### 5.3 Frontend

```bash
cd frontend
npm install
cp .env.example .env
npm start
```
Frontend runs at `http://localhost:3000` and talks to the backend at the URL in
`REACT_APP_API_BASE_URL`.

### 5.4 Try it out

- **Structured form (left panel):** fill in HCP name (autocomplete after seeding demo
  data), type, date/time, attendees, topics, materials/samples, sentiment, outcomes,
  follow-ups → click **Log Interaction**.
- **Conversational panel (right):** type e.g.
  `Met Dr. Smith, discussed Product X efficacy, positive sentiment, shared brochure`
  and press **Log** — the agent extracts fields via the LLM, saves the interaction,
  suggests follow-ups, and the structured form on the left auto-updates to match.
- Follow up with `Actually change the sentiment to negative` to see `edit_interaction`
  in action within the same session.

---

## 6. API reference (backend)

| Method | Path                          | Description                              |
|--------|-------------------------------|-------------------------------------------|
| GET    | `/api/health`                 | Health check                              |
| POST   | `/api/interactions`           | Create interaction (structured form)      |
| GET    | `/api/interactions`           | List recent interactions                  |
| GET    | `/api/interactions/{id}`      | Get one interaction                       |
| PUT    | `/api/interactions/{id}`      | Update/edit an interaction                |
| GET    | `/api/hcp/search?q=`          | Search HCPs (autocomplete)                |
| POST   | `/api/chat`                   | Send a chat message to the LangGraph agent |

Full interactive documentation is auto-generated by FastAPI at `/docs`.

---

