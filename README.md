# SpendTalk

Chat-based expense tracker. You describe your spending in plain language, and an AI agent decides
which of our functions to call.

| You type | What happens |
|---|---|
| "Spent 250 on pizza yesterday" | Agent calls `add_expense(amount=250, category="food", date=<yesterday>)` |
| "How much did I spend on food this week?" | Agent calls `get_total(...)` and answers "₹1,240" |
| "Show my last 5 expenses" | Agent calls `list_expenses(limit=5)` |
| "Delete the pizza one" | Agent finds it, **asks you to confirm**, then calls `delete_expense(id)` |

This is a learning project about **tool calling and AI agents**. The agent loop is written by hand
first and rebuilt with LangGraph only at the end. See [ROADMAP.md](ROADMAP.md).

---

## Tech stack

| Layer | Choice |
|---|---|
| Language | Python 3.11+ |
| API | FastAPI + Uvicorn |
| Database | SQLite (one local file, `data/spendtalk.db`) |
| LLM | Groq API with tool calling (`openai/gpt-oss-20b`, free tier) |
| Agent | Hand-written loop, then LangGraph |
| Frontend | Plain HTML, CSS, JavaScript (no build step) |
| Tests | pytest |

## How it works

```
message ─► LLM (sees the list of tools)
             │
             ├─ wants a tool? ─► run our Python function ─► send the result back to the LLM ─┐
             │                                                                               │
             │◄──────────────────────────── repeat (max 5 times) ◄───────────────────────────┘
             │
             └─ final answer ─► reply to the user
```

## Architecture

The backend has layers. Each layer may only call the layers below it, never the ones above.

```
api/       HTTP routes: read the request, call the agent or a service, return JSON
  ▼
agent/     the agent loop and the tool registry (tool name ─► service function)
  ▼
llm/       the Groq client and the prompts
services/  business logic: add, list, total, delete, validation
  ▼
db/        the SQLite connection and the table schema
```

If you know Express: `api/` is your routes and controllers, `services/` is your service layer,
`db/` is your models, and `core/config.py` is your `dotenv` + `config.js`.

### Safety rules

- The model **never writes SQL**. It can only call the fixed functions in the tool registry.
- Every query uses `?` placeholders. User or model text is never put into a SQL string.
- All input is validated in `services/` before it reaches the database, whoever sends it.
- Deleting always needs a clear "yes" from the user.
- Secrets are kept only in `.env`, which is never committed. `.env.example` lists the variable names.

---

## Project structure

The folders already exist (Step 0). The files are added by the roadmap steps.

```
ExpenseTalk/
├── backend/                  Python package. Run modules with: python -m backend.<module>
│   ├── main.py               FastAPI app: creates the app, mounts routers and static files
│   ├── core/
│   │   ├── config.py         settings read from .env (DB path, API key, model, agent type)
│   │   └── logger.py         logging setup
│   ├── db/
│   │   ├── connection.py     get_connection()
│   │   └── schema.py         create_table()
│   ├── services/             business logic (no AI, no HTTP)
│   │   ├── expenses.py       add_expense, list_expenses, get_total, delete_expense
│   │   └── validation.py     CATEGORIES and the amount, category and date checks
│   ├── llm/
│   │   ├── client.py         chat(messages, tools=None): wrapper around the Groq SDK
│   │   └── prompts.py        system prompt
│   ├── agent/
│   │   ├── tools.py          tool JSON schemas + TOOLS registry + run_tool()
│   │   ├── loop.py           run_agent(): the hand-written agent loop
│   │   └── graph.py          the same agent built with LangGraph
│   └── api/
│       ├── schemas.py        Pydantic request/response models
│       ├── expenses.py       GET /expenses
│       └── chat.py           POST /chat
├── frontend/                 served by FastAPI at http://127.0.0.1:8000
│   ├── index.html
│   ├── css/style.css
│   └── js/app.js
├── tests/
│   ├── conftest.py           shared fixtures (temporary database)
│   ├── fakes.py              FakeLLM for tests that need no network
│   ├── test_validation.py
│   ├── test_expenses.py
│   ├── test_agent.py
│   └── test_api.py
├── scripts/                  try-out scripts (the app never imports these)
├── docs/                     demo GIF and screenshots
├── data/                     SQLite file at runtime (ignored by git, except .gitkeep)
├── .env.example              variable names only, no real values
├── .gitignore
├── requirements.txt          runtime dependencies
├── requirements-dev.txt      -r requirements.txt + test tools
├── CLAUDE.md                 how we work on this project
├── ROADMAP.md                step-by-step build plan and progress log
├── LEARNINGS.md              notes from every step
└── README.md
```

### Conventions

- **Run from the project root**, always as a module: `python -m backend.core.config`, not
  `python backend/core/config.py`. This keeps imports like `from backend.db.connection import ...`
  working everywhere.
- **Absolute imports only** (`from backend.services.expenses import add_expense`).
- **Layers only call downward** (see Architecture). `services/` never imports from `agent/` or `api/`.
- `scripts/` is for experiments. The app and the tests never import from it.
- `.gitkeep` files only hold empty folders in git. Delete one once its folder has a real file.

---

## Setup and run

*(Filled in as the steps are completed. All commands are for Windows `cmd`.)*

---

## Roadmap

The step-by-step build plan and the progress log are in [ROADMAP.md](ROADMAP.md).
