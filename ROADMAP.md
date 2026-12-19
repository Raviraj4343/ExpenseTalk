# SpendTalk Roadmap

The step-by-step build plan. The rules are in `CLAUDE.md`. Say **"next step"** to build the first
step that is still `[ ]`. The notes from every step go into `LEARNINGS.md`.

Every step teaches **one idea**, changes at most 2 files, and adds about 40 lines of code or less.

Each step has:
- **Build**: what we write
- **Learn**: the one new idea
- **Done when**: how you check that it works

All commands run from the project root in Windows `cmd`, with the venv active.

---

## Phase 0: Skeleton

- [x] **Step 0: Folder skeleton**
  Build: every folder from the README's "Project structure", with empty `__init__.py` files in the Python
  folders and `.gitkeep` files in the others.
  Learn: `__init__.py` makes a folder a Python package. Git doesn't track empty folders, so we add `.gitkeep`.
  Done when: the tree matches the README.

## Phase 1: Project setup

- [ ] **Step 1: .gitignore**
  Build: `.gitignore` for `venv/`, `.env`, `__pycache__/`, `.pytest_cache/` and `data/*`, but keep `data/.gitkeep`.
  Learn: ignore rules, and using `!` to make an exception.
  Done when: `git status` does not show `venv/` or the database file.

- [ ] **Step 2: Virtual environment**
  Build: no code. Create `venv` and activate it.
  Learn: a venv is a per-project Python install, similar to a per-project `node_modules`.
  Done when: `where python` shows the path inside `venv\`.

- [ ] **Step 3: Requirements files**
  Build: `requirements.txt` (python-dotenv) and `requirements-dev.txt` (`-r requirements.txt` + pytest).
  Learn: runtime vs dev dependencies, like `dependencies` vs `devDependencies` in package.json.
  Done when: `pip install -r requirements-dev.txt` works.

- [ ] **Step 4: .env and .env.example**
  Build: `.env.example` with variable names only. Copy it to `.env` on your machine.
  Learn: secrets stay out of git, and the example file documents which variables the app needs.
  Done when: `.env` exists and `git status` does not show it.

- [ ] **Step 5: Settings module**
  Build: `backend/core/config.py`, which reads `DB_PATH` from `.env` with a default.
  Learn: `load_dotenv()` + `os.getenv()`, and running a file as a module with `python -m`.
  Done when: `python -m backend.core.config` prints the database path.

## Phase 2: Database (no AI yet)

- [ ] **Step 6: Connection**
  Build: `get_connection()` in `backend/db/connection.py`, using `row_factory = sqlite3.Row`.
  Learn: how sqlite3 connects to a file, and why rows that act like dicts are handy.
  Done when: `python -m backend.db.connection` prints the SQLite version.

- [ ] **Step 7: Create the table**
  Build: `create_table()` in `backend/db/schema.py` for `expenses` (id, amount, category, note, date, created_at).
  Learn: `CREATE TABLE IF NOT EXISTS`, column types and defaults.
  Done when: `python -m backend.db.schema` creates `data/spendtalk.db`.

- [ ] **Step 8: add_expense**
  Build: `add_expense(...)` in `backend/services/expenses.py`, and `scripts/try_expenses.py` to call it.
  Learn: `?` placeholders (never f-strings in SQL), `commit()` and `lastrowid`.
  Done when: `python -m scripts.try_expenses` prints the new id.

- [ ] **Step 9: list_expenses**
  Build: `list_expenses(limit=10)`, newest first, returned as a list of dicts.
  Learn: `ORDER BY`, `LIMIT`, and turning rows into plain dicts.
  Done when: the script prints your expenses.

- [ ] **Step 10: get_total (no filters)**
  Build: `get_total()` that returns the sum of all expenses.
  Learn: `SUM()`, and why an empty table gives `None` (`COALESCE`).
  Done when: the total matches what you added.

- [ ] **Step 11: get_total with filters**
  Build: optional `category`, `date_from` and `date_to`, building the `WHERE` part safely.
  Learn: building a query from optional filters while keeping the values as parameters.
  Done when: totals are correct with and without filters.

- [ ] **Step 12: delete_expense**
  Build: `delete_expense(expense_id)` that returns `True` or `False`.
  Learn: `rowcount` tells you how many rows a statement changed.
  Done when: an id that exists returns `True`, and a missing id returns `False`.

- [ ] **Step 13: Validate amount**
  Build: `validate_amount()` in `backend/services/validation.py`, used by `add_expense`.
  Learn: raising `ValueError` with a clear message (like `throw new Error`).
  Done when: `add_expense(-5, ...)` raises a clear error and saves nothing.

- [ ] **Step 14: Validate category**
  Build: a `CATEGORIES` constant and `validate_category()`.
  Learn: keeping a fixed list in one place, which the AI tools will use later too.
  Done when: `"pizza"` as a category is rejected, and `"food"` is accepted.

- [ ] **Step 15: Validate date**
  Build: `validate_date()` using `date.fromisoformat`.
  Learn: storing dates as `YYYY-MM-DD` text, which sorts and compares correctly.
  Done when: `"2026-13-40"` is rejected.

## Phase 3: Tests

- [ ] **Step 16: First pytest test**
  Build: `tests/test_validation.py` with tests for the three validators.
  Learn: how pytest finds tests, plain `assert`, and `pytest.raises`.
  Done when: `python -m pytest -v` passes.

- [ ] **Step 17: Temporary database fixture**
  Build: `tests/conftest.py` with a fixture that points `DB_PATH` at a temp file.
  Learn: fixtures (like `beforeEach`), `tmp_path` and `monkeypatch`.
  Done when: tests never touch `data/spendtalk.db`.

- [ ] **Step 18: Tests for add and list**
  Build: `tests/test_expenses.py`.
  Learn: arrange, act, assert.
  Done when: all tests pass.

- [ ] **Step 19: Tests for total and delete**
  Build: more tests in `tests/test_expenses.py`.
  Learn: testing edge cases (empty table, missing id).
  Done when: all tests pass.

## Phase 4: First contact with the AI

- [ ] **Step 20: Groq key and SDK**
  Build: add `groq` to requirements, `GROQ_API_KEY` and `GROQ_MODEL` to `.env.example` and `config.py`.
  Learn: how API keys are loaded at runtime and never written in code.
  Done when: `python -m backend.core.config` shows the key as found (never print the key itself).

- [ ] **Step 21: First LLM call**
  Build: `chat(messages)` in `backend/llm/client.py`.
  Learn: a chat completion request and the shape of the response.
  Done when: `python -m backend.llm.client` prints a reply to "Hello".

- [ ] **Step 22: Roles and history**
  Build: `scripts/try_history.py` that sends a short conversation.
  Learn: the `system`, `user` and `assistant` roles. The model is stateless: you send the history every time.
  Done when: the model remembers your name only when the history is sent.

- [ ] **Step 23: System prompt with today's date**
  Build: `build_system_prompt()` in `backend/llm/prompts.py`.
  Learn: the model doesn't know today's date unless you tell it.
  Done when: "what was the date yesterday?" gives the correct date.

- [ ] **Step 24: Describe one tool**
  Build: `scripts/first_tool_call.py` with a JSON schema for `add_expense`.
  Learn: a tool is a name, a description and JSON Schema parameters. The description is a prompt.
  Done when: the script prints the schema as valid JSON.

- [ ] **Step 25: See the tool call**
  Build: send "spent 250 on pizza yesterday" with `tools=[...]` and print `tool_calls`. Don't run anything.
  Learn: the model doesn't run code. It only *asks* you to run a function.
  Done when: the function name and arguments are printed.

- [ ] **Step 26: Run the tool once**
  Build: `json.loads` the arguments and call `add_expense(**args)`.
  Learn: the arguments arrive as a JSON string and must be parsed and checked.
  Done when: the expense appears in the database.

- [ ] **Step 27: Send the result back**
  Build: append the assistant message and a `tool` message with `tool_call_id`, then call the model again.
  Learn: the tool result is just another message in the conversation.
  Done when: the model replies something like "Added ₹250 for food".

- [ ] **Step 28: Text reply vs tool call**
  Build: send "hello" with tools attached and check `finish_reason`.
  Learn: the model chooses between answering and calling a tool, and your code must handle both.
  Done when: "hello" gives text, and "spent 100 on tea" gives a tool call.

## Phase 5: The agent loop

- [ ] **Step 29: All tool schemas**
  Build: `backend/agent/tools.py` with schemas for all 4 tools, using `CATEGORIES` as an enum.
  Learn: an `enum` in the schema limits what the model can send.
  Done when: `python -m backend.agent.tools` prints 4 tool names.

- [ ] **Step 30: Tool registry and dispatcher**
  Build: a `TOOLS` dict (name → function) and `run_tool(name, args)`.
  Learn: dispatch by name, like a route table in Express.
  Done when: `run_tool("get_total", {})` returns the real total.

- [ ] **Step 31: One round**
  Build: `run_agent(message)` in `backend/agent/loop.py`: call the model, run the tool calls, call the model again.
  Learn: one round of think → act → observe.
  Done when: "spent 80 on coffee" is saved and confirmed.

- [ ] **Step 32: The loop**
  Build: repeat until the model answers with text, at most 5 rounds.
  Learn: why a loop needs a stop condition and a safety limit.
  Done when: a question that needs 2 tools works.

- [ ] **Step 33: History in and out**
  Build: `run_agent(message, history)` returns the reply and the updated history.
  Learn: who owns the conversation state (the caller, not the agent).
  Done when: "and on transport?" works as a follow-up question.

- [ ] **Step 34: Logging**
  Build: `backend/core/logger.py`, used by the loop to log each round (tool, arguments, result).
  Learn: the `logging` module vs `print` (log levels, timestamps).
  Done when: you can follow every step the agent takes in the terminal.

- [ ] **Step 35: Date rules**
  Build: prompt rules for "yesterday", "last week" and "this month".
  Learn: the model turns relative dates into exact `YYYY-MM-DD` values when the prompt is clear.
  Done when: 3 date sentences are saved with the right date.

- [ ] **Step 36: Category rules**
  Build: prompt rules for mapping words to categories ("pizza" → food, "uber" → transport).
  Learn: examples in the prompt guide the model.
  Done when: 5 sentences are saved with the right category.

- [ ] **Step 37: Ask when information is missing**
  Build: a prompt rule to ask instead of guessing when the amount is missing.
  Learn: a good agent asks a question rather than inventing data.
  Done when: "spent on lunch" makes the agent ask "How much did you spend?".

- [ ] **Step 38: Find, then act**
  Build: a prompt rule to call `list_expenses` first to find the id of "the pizza one".
  Learn: chaining tools, where the output of one is the input of the next.
  Done when: the log shows `list_expenses` before `delete_expense`.

- [ ] **Step 39: Confirm before delete**
  Build: store a "pending delete" and only delete after the user says yes.
  Learn: risky actions need a human in the loop, enforced in code and not only in the prompt.
  Done when: "delete the pizza one" asks first, and only "yes" deletes it.

- [ ] **Step 40: Bad tool arguments**
  Build: catch `ValueError` and `TypeError` in `run_tool`, and return the error to the model as the tool result.
  Learn: errors are information. The model can fix its own call.
  Done when: a wrong argument leads to a corrected call or a polite message, not a crash.

- [ ] **Step 41: Unknown tool name**
  Build: handle a tool name that isn't in `TOOLS`.
  Learn: never trust model output, even names.
  Done when: a fake unknown tool gives an error message, not a crash.

- [ ] **Step 42: Groq errors**
  Build: handle rate limits and network errors in `llm/client.py`, with one retry.
  Learn: external APIs fail. Retry once, then fail with a clear message.
  Done when: a wrong API key gives a clear message instead of a traceback.

- [ ] **Step 43: Fake LLM**
  Build: `tests/fakes.py` with a `FakeLLM` that returns scripted replies.
  Learn: dependency injection: pass the LLM in so tests can swap it out.
  Done when: the agent runs with `FakeLLM` and no network.

- [ ] **Step 44: Agent tests: happy path**
  Build: `tests/test_agent.py`: a tool call is made, the tool runs, and the final text comes back.
  Learn: testing behaviour without calling the real model.
  Done when: the tests pass with the internet turned off.

- [ ] **Step 45: Agent tests: limits and errors**
  Build: tests for the 5-round limit, an unknown tool and bad arguments.
  Learn: testing the safety rails.
  Done when: all tests pass.

## Phase 6: Web app

- [ ] **Step 46: FastAPI hello**
  Build: `backend/main.py` with `GET /health`. Add fastapi and uvicorn to requirements.
  Learn: FastAPI vs Express, and Uvicorn as the server (like `node server.js`).
  Done when: `uvicorn backend.main:app --reload` and http://127.0.0.1:8000/health returns `{"status": "ok"}`.

- [ ] **Step 47: Expenses router**
  Build: `backend/api/expenses.py` with `GET /expenses`, included in `main.py`.
  Learn: `APIRouter`, like `express.Router()`.
  Done when: `/docs` shows the route and it returns your expenses.

- [ ] **Step 48: Request and response models**
  Build: `backend/api/schemas.py` with `ChatRequest` and `ChatResponse`.
  Learn: Pydantic validates request bodies (like Zod or Joi).
  Done when: the models import cleanly and reject a bad body.

- [ ] **Step 49: Chat endpoint**
  Build: `backend/api/chat.py` with `POST /chat` that calls `run_agent`.
  Learn: a route is a thin layer: validate, call the logic, return.
  Done when: you can chat through `/docs`.

- [ ] **Step 50: API error handling**
  Build: return clear HTTP errors when the agent or the LLM fails.
  Learn: `HTTPException` and choosing status codes (400 vs 502).
  Done when: a broken API key gives a 502 with a clear message.

- [ ] **Step 51: API tests**
  Build: `tests/test_api.py` with `TestClient` and `FakeLLM`.
  Learn: testing HTTP routes without starting a server (like supertest).
  Done when: all tests pass.

- [ ] **Step 52: Serve the frontend**
  Build: mount `frontend/` as static files in `main.py`, with a minimal `index.html`.
  Learn: `StaticFiles`, like `express.static()`.
  Done when: http://127.0.0.1:8000 shows the page.

- [ ] **Step 53: Chat layout**
  Build: the chat box, input and send button in `index.html`.
  Learn: semantic HTML for a chat UI.
  Done when: the page shows the layout without styles.

- [ ] **Step 54: Styles**
  Build: `frontend/css/style.css`.
  Learn: a simple flex layout for chat bubbles.
  Done when: the page looks like a chat app.

- [ ] **Step 55: Send a message**
  Build: `frontend/js/app.js` that `fetch`es `POST /chat` and shows the reply.
  Learn: calling your own API from the browser.
  Done when: one message and one reply work.

- [ ] **Step 56: Keep the history**
  Build: keep the history in JS and send it with every message.
  Learn: the browser holds the conversation state, because the server is stateless.
  Done when: follow-up questions work in the browser.

- [ ] **Step 57: Expenses table**
  Build: a table that loads from `GET /expenses` on page load.
  Learn: rendering rows from JSON.
  Done when: your expenses show in the table.

- [ ] **Step 58: Refresh after chat**
  Build: reload the table after each chat reply.
  Learn: keeping two parts of the UI in sync.
  Done when: adding an expense in the chat updates the table.

## Phase 7: LangGraph

- [ ] **Step 59: LangGraph basics**
  Build: `scripts/langgraph_basics.py`, a tiny graph (state + 2 nodes + 1 edge). Add langgraph to requirements.
  Learn: state, node and edge.
  Done when: you can explain each part.

- [ ] **Step 60: Conditional edge**
  Build: add a branch to the toy graph.
  Learn: a conditional edge is the graph version of an `if`.
  Done when: different inputs take different paths.

- [ ] **Step 61: Model node**
  Build: `backend/agent/graph.py` with a node that calls the LLM.
  Learn: mapping our loop's "call the model" step to a node.
  Done when: the graph answers "hello".

- [ ] **Step 62: Tools node and loop edge**
  Build: a tools node and a conditional edge for "tool or answer".
  Learn: the hand-written `while` loop becomes graph edges.
  Done when: it answers the same test messages as `loop.py`.

- [ ] **Step 63: Switch agents**
  Build: an `AGENT_TYPE` setting in `config.py` that `api/chat.py` uses to pick the loop or the graph.
  Learn: choosing an implementation with configuration, not code edits.
  Done when: changing `.env` switches the agent.

- [ ] **Step 64: Compare agents**
  Build: `scripts/compare_agents.py` that sends the same messages through both agents.
  Learn: checking two implementations against each other.
  Done when: both agents give the same results.

## Phase 8: Ship

- [ ] **Step 65: Setup and run docs**
  Build: fill in the "Setup and run" section of the README.
  Done when: someone else can run the project from the README alone.

- [ ] **Step 66: Loop vs LangGraph write-up**
  Build: a README section that compares the two agents.
  Done when: it explains the trade-offs in a few short paragraphs.

- [ ] **Step 67: Demo GIF**
  Build: record a demo and save it to `docs/`.
  Done when: the GIF shows in the README.

- [ ] **Step 68: Deploy (optional)**
  Build: deploy to a free host.
  Done when: the app works at a public URL.

---

## Progress log

| Date | Step | What was done |
|---|---|---|
| 2026-12-19 | 0 | Created the folder skeleton (`__init__.py` and `.gitkeep` placeholders) |
