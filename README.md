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
| Backend language | Python 3.11+ |
| API | FastAPI + Uvicorn, with Pydantic for validation |
| Database | PostgreSQL on [Neon](https://neon.tech) (free tier), using the `psycopg` 3 driver and plain SQL |
| LLM | Groq API with tool calling (`openai/gpt-oss-20b`, free tier) |
| Agent | Hand-written loop, then LangGraph |
| Frontend | React + Vite + Tailwind CSS (JavaScript, JSX) |
| Tests | pytest (backend) |

### Why this stack

- **PostgreSQL**: expenses are structured rows, and the app is mostly sums and filters, which is
  what SQL is built for. `NUMERIC` stores money exactly, constraints reject bad data, and
  transactions keep the data consistent. Neon hosts it for free, so there's nothing to install.
- **Plain SQL, no ORM**: you see and understand every query, and the model can never write one.
- **FastAPI**: the standard way to serve Python AI code. It works much like Express.
- **React + Vite + Tailwind**: a modern UI with a fast dev server and no hand-written CSS files.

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

```
React app (Vite, :5173) ──/api/*──► FastAPI (:8000) ──► agent ──► Groq
                                         │                │
                                         └──► services ◄──┘
                                                 │
                                                 ▼
                                        PostgreSQL (Neon)
```

In development, Vite forwards (proxies) `/api/*` requests to FastAPI, so no CORS setup is needed.
In production, FastAPI serves the built React app from `frontend/dist`, so everything runs from one server.

The backend has layers. Each layer may only call the layers below it, never the ones above.

```
api/       HTTP routes: read the request, call the agent or a service, return JSON
  ▼
agent/     the agent loop and the tool registry (tool name ─► service function)
  ▼
llm/       the Groq client and the prompts
services/  business logic: add, list, total, delete, validation
  ▼
db/        the PostgreSQL connection pool and the table schema
```

If you know Express: `api/` is your routes and controllers, `services/` is your service layer,
`db/` is your models, and `core/config.py` is your `dotenv` + `config.js`.

### Safety rules

- The model **never writes SQL**. It can only call the fixed functions in the tool registry.
- Every query uses `%s` parameters. User or model text is never put into a SQL string.
- Input is checked twice: in `services/` (clear error messages) and by database constraints (the safety net).
- Money is stored as `NUMERIC(10,2)` and handled as `Decimal` in Python, never as a float.
- Deleting always needs a clear "yes" from the user.
- Tests run against a separate Neon branch, never against the real data.
- Secrets are kept only in `.env`, which is never committed. `.env.example` lists the variable names.

---

## Project structure

The backend folders already exist (Step 0). `frontend/` is created by Vite in its roadmap step.
The files are added by the roadmap steps.

```
ExpenseTalk/
├── backend/                  Python package. Run modules with: python -m backend.<module>
│   ├── main.py               FastAPI app: lifespan (opens the DB pool), routers, serves frontend/dist
│   ├── core/
│   │   ├── config.py         settings read from .env (DATABASE_URL, API key, model, agent type)
│   │   └── logger.py         logging setup
│   ├── db/
│   │   ├── connection.py     get_connection(), later a connection pool
│   │   └── schema.py         create_table() with types and constraints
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
│       ├── expenses.py       GET /api/expenses
│       └── chat.py           POST /api/chat
├── frontend/                 React app (created by Vite)
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js        React + Tailwind plugins, /api proxy to FastAPI
│   └── src/
│       ├── main.jsx          entry point
│       ├── App.jsx           page layout and shared state
│       ├── index.css         Tailwind import
│       ├── api/client.js     fetch wrappers for /api (the only place that calls the backend)
│       └── components/
│           ├── ChatWindow.jsx
│           ├── MessageBubble.jsx
│           ├── ChatInput.jsx
│           └── ExpensesTable.jsx
├── tests/
│   ├── conftest.py           shared fixtures (test database on a Neon branch)
│   ├── fakes.py              FakeLLM for tests that need no network
│   ├── test_validation.py
│   ├── test_expenses.py
│   ├── test_agent.py
│   └── test_api.py
├── scripts/                  try-out scripts (the app never imports these)
├── docs/                     demo GIF and screenshots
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

- **Run Python from the project root**, always as a module: `python -m backend.core.config`, not
  `python backend/core/config.py`. This keeps imports like `from backend.db.connection import ...`
  working everywhere.
- **Absolute imports only** (`from backend.services.expenses import add_expense`).
- **Layers only call downward** (see Architecture). `services/` never imports from `agent/` or `api/`.
- **Every API route starts with `/api`**, so it never clashes with frontend routes.
- **Frontend calls the backend only through `src/api/client.js`**, never with `fetch` inside components.
- `scripts/` is for experiments. The app and the tests never import from it.
- `.gitkeep` files only hold empty folders in git. Delete one once its folder has a real file.

---

## Setup and run

*(Filled in as the steps are completed. All commands are for Windows `cmd`.)*

---

## Roadmap

The step-by-step build plan and the progress log are in [ROADMAP.md](ROADMAP.md).
