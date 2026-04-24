# Walkthrough

Architecture, structure, technical decisions, AI usage, risks, and how to extend this project.

## Architecture Overview

```
┌───────────────┐       HTTP/JSON        ┌───────────────┐       SQL        ┌──────────┐
│  React + Redux│ ◄────────────────────► │    FastAPI     │ ◄──────────────► │  SQLite  │
│  (Port 3000)  │                        │  (Port 5000)  │                  │  / Postgres│
└───────────────┘                        └───────┬───────┘                  └──────────┘
                                                 │
                                                 │ (AI Chat endpoint)
                                                 ▼
                                        ┌────────────────┐
                                        │   LangGraph    │
                                        │  ReAct Agent   │
                                        └───────┬────────┘
                                                │
                                         ┌──────┴──────┐
                                         ▼             ▼
                                    ┌─────────┐  ┌──────────┐
                                    │  Groq   │  │ 6 Tools  │
                                    │  LLM    │  │ (DB ops) │
                                    └─────────┘  └──────────┘
```

**Frontend** talks to **FastAPI** over REST. The `/api/chat` endpoint invokes the **LangGraph agent**, which uses **Groq's gemma2-9b-it** model to understand natural language and calls **tools** that operate on the database.

## How the Two Input Modes Work

### Mode 1: Structured Form (Left Panel)

User fills in form fields → Redux dispatches `createInteraction` → POST `/api/interactions/` → FastAPI validates with Pydantic → SQLAlchemy saves to DB → Response shown in UI.

This path has **no AI involvement**. It's a straightforward CRUD operation with validation.

### Mode 2: AI Chat (Right Panel)

User types natural language → Redux dispatches `sendMessage` → POST `/api/chat/` → LangGraph agent processes message → LLM decides which tool to call → Tool executes DB operation → LLM generates response → Shown in chat.

The **LLM acts as a natural language interface** to the same database operations.

## LangGraph Agent Architecture

The agent uses a simple **ReAct (Reasoning + Acting) loop**:

```
User Message
    │
    ▼
┌─────────┐  "I should search for this HCP"   ┌───────────────┐
│   LLM   │ ─────────────────────────────────► │  search_hcp   │
│ (Groq)  │                                    │    tool        │
│         │ ◄────────────────────────────────── │               │
│         │  "Found Dr. Sharma (ID: 1)"        └───────────────┘
│         │
│         │  "Now I'll log the interaction"    ┌───────────────┐
│         │ ─────────────────────────────────► │log_interaction │
│         │                                    │    tool        │
│         │ ◄────────────────────────────────── │               │
│         │  "Logged interaction ID: 5"        └───────────────┘
│         │
│         │  "I'll respond to the user"
│         │
    │
    ▼
Response: "I've logged your meeting with Dr. Sharma..."
```

### The 6 Tools in Detail

1. **`log_interaction`**: Takes extracted entities (HCP name, date, topics, sentiment, materials, samples) and creates DB records. If the HCP doesn't exist, it creates one automatically. This makes conversational logging seamless.

2. **`edit_interaction`**: Takes an interaction ID and updated fields. Only modifies fields that are provided, leaving others unchanged. Validates enum values (sentiment, type).

3. **`search_hcp`**: Searches both name and specialty fields with ILIKE (case-insensitive partial match). Returns up to 10 results with IDs so the agent can reference them.

4. **`get_interaction_history`**: Retrieves the last N interactions for a given HCP. Useful for context when the user asks "what was my last meeting with Dr. X about?"

5. **`suggest_follow_ups`**: Analyzes the interaction's topics, sentiment, and outcomes to generate specific follow-up suggestions. Uses rule-based logic (topic keywords, sentiment) rather than another LLM call.

6. **`summarize_topics`**: Formats raw notes for the LLM to summarize. Since the LLM is already in the loop, it handles the summarization in its response.

## Database Design

```
hcps                    interactions               attendees
├── id (PK)            ├── id (PK)               ├── id (PK)
├── name               ├── hcp_id (FK → hcps)    ├── interaction_id (FK)
├── specialty           ├── interaction_type       └── name
├── institution         ├── date
├── email               ├── time                   materials_shared
├── phone               ├── topics                ├── id (PK)
└── created_at          ├── sentiment             ├── interaction_id (FK)
                        ├── outcomes               └── material_name
                        ├── follow_up_actions
                        ├── ai_summary             samples_distributed
                        ├── created_at            ├── id (PK)
                        └── updated_at            ├── interaction_id (FK)
                                                   ├── sample_name
                                                   └── quantity
```

**Why separate tables for attendees/materials/samples?** Because an interaction can have multiple of each. A flat table with comma-separated values would make querying and reporting harder.

## State Management (Redux)

Three slices, each handling one domain:

- **`interactionSlice`** — CRUD for interactions + current selection
- **`chatSlice`** — Chat messages array + AI suggestions
- **`hcpSlice`** — HCP search results + create

Each slice uses `createAsyncThunk` for API calls. The pattern is consistent: pending → loading=true, fulfilled → update state, rejected → set error.

## AI Usage

I used AI tools to help build this project. Here's what I used and how I verified it:

### What AI helped with:
- Scaffolding the FastAPI project structure and boilerplate
- Generating SQLAlchemy models from the spec
- Writing Pydantic schemas with validators
- Creating the LangGraph agent with ReAct pattern
- Building React components matching the reference design
- Writing test cases

### How I verified AI output:
- Checked all SQL is parameterized (no string injection)
- Verified Pydantic schemas enforce required fields and value ranges
- Confirmed the LangGraph tools have proper docstrings (the LLM reads these)
- Tested that invalid data returns 422/400 errors, not 500s
- Made sure Redux state updates are immutable (Redux Toolkit handles this)
- Reviewed CORS settings restrict origins properly

## Risks & Weaknesses

| Risk | Severity | Mitigation |
|------|----------|------------|
| No authentication | High | Acceptable for assessment; add JWT later |
| Groq API dependency | Medium | Form works without it; only chat needs the API |
| SQLite write locks | Low | Fine for single user; swap to PostgreSQL for multi-user |
| Agent hallucination | Medium | Tools validate data before DB writes; bad data rejected |
| No conversation memory | Low | Each chat message is stateless; could add session history |
| XSS in chat responses | Low | React auto-escapes; we never use dangerouslySetInnerHTML |

## Extension Approach

### Add a new agent tool
1. Write the function with `@tool` decorator in `backend/app/agent/tools.py`
2. Add it to the `ALL_TOOLS` list
3. The LLM automatically discovers it via the tool's docstring — no graph changes needed

### Add authentication
1. Add a `users` table, add `user_id` FK to interactions and HCPs
2. Use `fastapi-users` or a simple JWT middleware
3. Filter all queries by `current_user.id`
4. Add login page in the frontend

### Add a new field to Interactions
1. Add column in `models.py`
2. Add field in `schemas.py` (InteractionCreate, InteractionUpdate, InteractionResponse)
3. Update `_format_interaction()` in the routes
4. Add form field in `InteractionForm.jsx`
5. Add test case
6. Run `alembic` migration (or recreate DB in dev)

### Switch to PostgreSQL
1. Change `DATABASE_URL` in `.env` to `postgresql://...`
2. Install `psycopg2-binary`
3. Remove the `check_same_thread` SQLite workaround in `database.py`
4. Everything else works as-is (SQLAlchemy abstracts the dialect)

Changes stay contained to 2-3 files. The structure supports growth without rewrites.
