# HCP CRM — AI-First Interaction Logger

A simple CRM system for pharmaceutical field reps to log interactions with Healthcare Professionals (HCPs). Supports both a **structured form** and **conversational AI chat** for logging.

## Tech Stack

| Layer | Tech |
|-------|------|
| Frontend | React 18 + Redux Toolkit |
| Backend | Python + FastAPI |
| AI Agent | LangGraph + Groq (gemma2-9b-it) |
| Database | SQLite (dev) / PostgreSQL (prod) |
| Font | Google Inter |

## Project Structure

```
backend/
  app/
    main.py           # FastAPI entry point
    config.py          # Settings (DB, Groq API key)
    database.py        # SQLAlchemy setup
    models.py          # DB models (HCP, Interaction, etc.)
    schemas.py         # Pydantic request/response schemas
    routes/
      hcps.py          # HCP CRUD endpoints
      interactions.py  # Interaction CRUD endpoints
      chat.py          # AI chat endpoint
    agent/
      graph.py         # LangGraph ReAct agent
      tools.py         # 6 agent tools
      prompts.py       # System prompts
  tests/
    test_api.py        # 25 API test cases
  seed.py              # Sample data seeder
  run.py               # Entry point

frontend/
  src/
    store/             # Redux store + slices
    api/               # API call helpers
    components/
      LogInteraction/  # Main page with form + chat
    App.jsx
```

## How to Run

### 1. Backend

```bash
cd backend
pip install -r requirements.txt
python run.py
```

Backend runs on `http://localhost:5000`.

**Seed sample data (optional):**
```bash
cd backend
python seed.py
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs on `http://localhost:3000` with API proxy to the backend.

### 3. Environment Variables

Create a `backend/.env` file:
```
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=gemma2-9b-it
DATABASE_URL=sqlite:///./hcp_crm.db
```

For PostgreSQL:
```
DATABASE_URL=postgresql://user:password@localhost:5432/hcp_crm
```

### 4. Running Tests

```bash
cd backend
pytest tests/ -v
```

## Approach

I chose an **HCP Interaction Logger** because it:
- Directly matches the pharmaceutical CRM domain
- Has clear validation needs (dates, sentiment, categories)
- Provides a natural use case for AI (entity extraction from natural language)
- Demonstrates both structured forms and conversational UI

### Key Technical Decisions

1. **FastAPI over Flask** — better async support, automatic schema validation with Pydantic, built-in OpenAPI docs
2. **SQLAlchemy** — lightweight ORM, supports both SQLite (dev) and PostgreSQL (prod) with zero code changes
3. **Redux Toolkit** — required by spec; used for managing form state, chat messages, and HCP data
4. **LangGraph ReAct agent** — simple loop: LLM decides → calls tool → LLM responds. No complex graph needed
5. **Groq gemma2-9b-it** — fast inference, good at entity extraction and following structured instructions
6. **Two-column layout** — form on left, AI chat on right, matching the reference design

## LangGraph Agent & Tools

The agent uses a **ReAct pattern**: the LLM reads the user message, decides which tool to call, executes it, and formulates a response.

### Six Agent Tools

| Tool | Description |
|------|-------------|
| `log_interaction` | Extracts entities from natural language (HCP name, date, sentiment, topics, etc.) and creates a DB record. Auto-creates HCP if not found. |
| `edit_interaction` | Modifies specific fields on an existing interaction by ID. Validates field values. |
| `search_hcp` | Searches HCPs by name or specialty. Returns matching results with IDs. |
| `get_interaction_history` | Retrieves the last N interactions for a given HCP. Helps with context. |
| `suggest_follow_ups` | Analyzes interaction context (topics, sentiment) and generates 2-3 specific follow-up actions. |
| `summarize_topics` | Takes raw meeting notes and produces a concise CRM-ready summary. |

### Example Chat Flow

```
User: "Met Dr. Sharma today, discussed OncoBoost Phase III trial results. 
       She was very positive and wants to prescribe for eligible patients. 
       Shared the brochure and gave 3 samples."

Agent: [calls log_interaction tool with extracted entities]
  → HCP: Dr. Sharma
  → Type: meeting
  → Date: 2025-04-19
  → Topics: OncoBoost Phase III trial results
  → Sentiment: positive
  → Outcomes: wants to prescribe for eligible patients
  → Materials: OncoBoost brochure
  → Samples: OncoBoost (qty: 3)

Agent: "I've logged your meeting with Dr. Sharma. Recorded the Phase III 
        discussion, positive sentiment, and the brochure + 3 samples. 
        Would you like me to suggest follow-up actions?"
```

## Assumptions

- Single user / no authentication (field rep's personal tool)
- Categories and interaction types are predefined enums
- SQLite is fine for development, PostgreSQL recommended for production
- Groq API key must be provided for AI chat to work (form works without it)
- Voice note summarization shown in UI but not implemented (would need speech-to-text API)

## Limitations

- **No auth** — anyone with access can see all data
- **No pagination** — fine for typical field rep volumes
- **Voice notes** — UI shows the button but speech-to-text isn't implemented
- **Date validation** — checks format but not calendar validity
- **Agent context** — each chat message is independent (no conversation memory across sessions)
- **No offline support** — requires internet for both backend and Groq API

## What Could Be Improved

- Add JWT-based authentication
- Add conversation memory (persist chat history per session)
- Implement voice-to-text with Whisper API
- Add reporting dashboard (interactions over time, sentiment trends)
- Implement full-text search across all interactions
- Add export to CSV/PDF for compliance
- Switch to PostgreSQL with proper migrations (Alembic)
