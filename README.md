# SpendTalk: chat-based expense tracker

Track your expenses by chatting in normal language. An AI agent understands what you mean and
decides which function to call.

| You type | What happens |
|---|---|
| "Spent 250 on pizza yesterday" | AI calls `add_expense(amount=250, category="food", date=<yesterday>)` |
| "How much did I spend on food this week?" | AI calls `get_total(...)` and answers "₹1,240" |
| "Show my last 5 expenses" | AI calls `list_expenses(limit=5)` |
| "Delete the pizza one" | AI finds it, **asks you to confirm**, then calls `delete_expense(id)` |

Built step by step as a learning project about **tool calling and AI agents**.

## Tech stack

| Part | Tool |
|---|---|
| Backend API | Python, FastAPI, Uvicorn |
| Database | SQLite (one local file) |
| LLM | Groq API with tool calling (`openai/gpt-oss-20b`, free tier) |
| Agent | Hand-written agent loop first, then LangGraph |
| Frontend | Plain HTML, CSS, JavaScript |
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

The AI never writes SQL. It can only call our fixed, tested functions.

## Setup and run

*(Filled in as the steps are completed.)*

---

## Build plan

Rules are in `CLAUDE.md`. Say **"next step"** to build the first unchecked step.
Every step is small: one idea, one or two files, short code you can read in a few minutes.
Notes from every step are saved in `LEARNINGS.md`.

### Phase 1: Project setup

- [ ] **Step 1: Folders and .gitignore**
  Build: folders `backend/`, `frontend/`, `tests/`, `data/` and a `.gitignore`.
  Done when: the folders exist and `.gitignore` lists `venv/`, `.env`, `data/`, `__pycache__/`.

- [ ] **Step 2: venv and requirements**
  Build: `requirements.txt` with only what we need now (python-dotenv, pytest) and `.env.example`.
  Done when: the venv activates and `pip install -r requirements.txt` works.

- [ ] **Step 3: Settings file**
  Build: `backend/config.py` with the database path and the API key name, read from `.env`.
  Done when: `python backend/config.py` prints the database path.

### Phase 2: Database (no AI yet)

- [ ] **Step 4: Create the table**
  Build: `backend/db.py` with `get_connection()` and `create_table()` for `expenses`
  (id, amount, category, note, date, created_at).
  Done when: running it creates `data/spendtalk.db` with the table.

- [ ] **Step 5: add_expense**
  Build: `add_expense(amount, category, note, date)` in `backend/expenses.py`, using `?` placeholders.
  Done when: a small script adds one expense and prints its id.

- [ ] **Step 6: list_expenses**
  Build: `list_expenses(limit=10)`, newest first, returned as a list of dicts.
  Done when: it prints the expenses you added.

- [ ] **Step 7: get_total**
  Build: `get_total(category=None, date_from=None, date_to=None)`.
  Done when: totals are correct with and without a category and dates.

- [ ] **Step 8: delete_expense**
  Build: `delete_expense(expense_id)` that returns whether something was deleted.
  Done when: deleting an id that exists returns True, and a missing id returns False.

- [ ] **Step 9: Validation**
  Build: reject amount ≤ 0, categories not in a fixed list, and bad dates, with clear error messages.
  Done when: bad input raises a clear error instead of saving.

- [ ] **Step 10: Tests for add and list**
  Build: `tests/test_expenses.py` with a temporary database fixture.
  Done when: `python -m pytest -v` passes.

- [ ] **Step 11: Tests for total, delete and validation**
  Build: more tests in the same file.
  Done when: all tests pass.

### Phase 3: First contact with the AI

- [ ] **Step 12: First LLM call**
  Build: `backend/llm.py` with `chat(messages)` using the Groq SDK. Add `groq` to requirements.
  Done when: a test script prints a reply to "Hello".

- [ ] **Step 13: System prompt with today's date**
  Build: a system prompt that says what SpendTalk is and gives today's date.
  Done when: asking "what is the date yesterday?" gives the correct date.

- [ ] **Step 14: Describe one tool and SEE the tool call**
  Build: a JSON schema for `add_expense`. Send "spent 250 on pizza yesterday" and only
  **print** the tool call. Don't run it.
  Done when: the function name and arguments are printed as JSON.

- [ ] **Step 15: Run the tool once**
  Build: run `add_expense` with the model's arguments and print the result.
  Done when: the expense appears in the database.

- [ ] **Step 16: Send the result back**
  Build: send the tool result to the model as a `tool` message and print its final reply.
  Done when: the model replies something like "Added ₹250 for food".

### Phase 4: The agent loop

- [ ] **Step 17: Tool registry**
  Build: `backend/tools.py`, with schemas for all 4 tools and a dict mapping tool name → function.
  Done when: `TOOLS["get_total"]` runs the real function.

- [ ] **Step 18: The loop**
  Build: `backend/agent.py` with `run_agent(message, history)`: call model → run tools → repeat,
  max 5 rounds.
  Done when: "how much did I spend on food this week?" gives the correct total.

- [ ] **Step 19: Logging**
  Build: print each round in the terminal (tool name, arguments, result).
  Done when: you can follow every step the agent takes in the terminal.

- [ ] **Step 20: Dates and categories**
  Build: prompt rules for "yesterday", "last week", "this month" and for mapping words to
  categories ("pizza" → food, "uber" → transport).
  Done when: 5 different test sentences are saved with the right date and category.

- [ ] **Step 21: Ask when information is missing**
  Build: prompt rule: ask instead of guessing when the amount is missing.
  Done when: "spent on lunch" makes the AI ask "How much did you spend?".

- [ ] **Step 22: Confirm before delete**
  Build: store a "pending delete" and only delete after the user says yes.
  Done when: "delete the pizza one" asks first, and only "yes" deletes it.

- [ ] **Step 23: Handle errors**
  Build: friendly handling of bad tool arguments, an unknown tool name and Groq rate limits.
  Done when: a wrong argument gives a message to the user instead of a crash.

- [ ] **Step 24: Agent tests with a fake LLM**
  Build: `tests/test_agent.py` with a fake model that returns tool calls (no API calls).
  Done when: the tests pass with the internet turned off.

### Phase 5: Web app

- [ ] **Step 25: FastAPI basics**
  Build: `backend/main.py` with `/health` and `GET /expenses`. Add fastapi and uvicorn to requirements.
  Done when: both work on the `/docs` page.

- [ ] **Step 26: Chat endpoint**
  Build: `POST /chat {message, history}` that calls `run_agent`.
  Done when: you can chat through `/docs`.

- [ ] **Step 27: Chat page layout**
  Build: `frontend/index.html` and `style.css` (chat box, input, send button), served by FastAPI.
  Done when: the page opens at http://127.0.0.1:8000.

- [ ] **Step 28: Chat page logic**
  Build: `frontend/script.js` to send messages, show replies and keep the history.
  Done when: you can chat in the browser.

- [ ] **Step 29: Recent expenses table**
  Build: a small table that loads from `GET /expenses` and refreshes after each message.
  Done when: adding an expense in the chat updates the table.

### Phase 6: LangGraph

- [ ] **Step 30: LangGraph basics**
  Build: a tiny separate example graph (state + 2 nodes + 1 edge) to learn the ideas.
  Done when: you can explain state, node and edge.

- [ ] **Step 31: Agent as a graph**
  Build: `backend/agent_graph.py` with the same tools, using a conditional edge for "tool or answer".
  Done when: it answers the same test messages correctly.

- [ ] **Step 32: Switch and compare**
  Build: a setting in `config.py` to choose the agent, plus a script that runs the same messages
  through both.
  Done when: both agents give the same results.

- [ ] **Step 33: Document and ship**
  Build: the setup and run section, a "Hand-written loop vs LangGraph" section, a demo GIF,
  and deployment if possible.
  Done when: someone else can run the project from the README alone.

---

## Progress log

| Date | Step | What was done |
|---|---|---|
| | | |