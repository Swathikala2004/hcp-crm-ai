# AI Guidance

Rules for AI tools (Copilot, Claude, ChatGPT, etc.) when working on this HCP CRM project.

## Main Rule

**Keep it simple.** This is a small assessment project. Don't over-engineer it. 

I'm a fresher/junior developer. Code should look like something a careful beginner would write — readable, clean, not fancy.

## Project Context

This is a CRM tool for pharmaceutical field reps to log meetings with doctors (HCPs). It has:
- A form for structured data entry
- An AI chat for conversational logging
- A Flask/FastAPI backend with SQLite
- A React + Redux frontend

## What You Should Do

- Write clear, simple code with good variable names
- Keep files small — one component per file, one route per file
- Validate all user inputs on the backend (never trust the frontend)
- Use parameterized SQL queries or ORM (never raw string concatenation)
- Return meaningful error messages from the API
- Write tests for the main happy paths and obvious error cases
- Use basic logging for important operations (create, update, delete)

## What You Should NOT Do

- **Don't add authentication** — this is single-user for now
- **Don't add Docker, CI/CD, or deployment configs** unless asked
- **Don't add TypeScript** — plain JavaScript is fine for this scope
- **Don't create abstract base classes** for things with one implementation
- **Don't use advanced design patterns** (factory, observer, decorator, etc.)
- **Don't add caching layers** — SQLite is fast enough here
- **Don't add WebSockets** for the chat — simple HTTP POST is fine
- **Don't add rate limiting or API keys** for the internal API
- **Don't refactor working code** just because it could be "better"
- **Don't add features that weren't asked for**

## Frontend Rules

- Use Redux Toolkit (required by spec) but keep slices simple
- No routing library needed — it's a single page
- No CSS frameworks — plain CSS is cleaner and shows understanding
- No additional state libraries (MobX, Zustand, etc.)
- Keep components under 150 lines
- Use Google Inter font from CDN

## Backend Rules

- FastAPI with Pydantic for validation (automatic)
- SQLAlchemy ORM — simple models, no complex relationships beyond what's needed
- One route file per resource (hcps, interactions, chat)
- LangGraph with ReAct pattern — don't build a complex multi-step graph
- All 6 tools must be defined with proper docstrings so the LLM knows how to use them

## Testing Rules

- Use FastAPI TestClient with SQLite in-memory
- Test each endpoint: create, read, update, delete
- Test validation: missing fields, invalid data
- Don't mock the database — use real in-memory DB
- Don't test the LangGraph agent directly (needs API key) — test the REST endpoints

## When Making Changes

1. Read the existing code first
2. Make the smallest change that works
3. Run tests before pushing
4. If adding a new endpoint, add tests too
5. Don't change unrelated files
