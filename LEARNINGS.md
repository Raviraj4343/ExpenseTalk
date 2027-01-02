# Learnings

## Step 1: .gitignore

- Never commit secrets (`.env`); once pushed, a key must be treated as leaked and rotated.
- Never commit what can be rebuilt: installed packages (`venv/`, `node_modules/`) and generated files (caches, `dist/`).
- A pattern ending in `/` matches only folders, at any depth in the repo.
- `.gitignore` only affects untracked files; a file already committed stays tracked until `git rm --cached`.
- `git check-ignore -v <path>` shows which rule ignores a file, which helps with debugging.

## Step 2: Virtual environment

- A venv is a per-project copy of Python with its own `site-packages`, like a per-project `node_modules`.
- `python -m venv venv` creates it; `venv\Scripts\activate` (cmd) turns it on for that terminal only.
- Activating only puts `venv\Scripts` first on `PATH`, so `python` and `pip` point to the venv.
- Without activation, `pip install` puts packages in the global Python, where every project shares them.
- The venv is never committed; it is rebuilt from `requirements.txt`, the same way `node_modules` is rebuilt from `package.json`.

**Commands (cmd):**
- `python -m venv venv`: create a venv in the folder `venv` (run once per project).
- `venv\Scripts\activate`: turn the venv on in this terminal; the prompt shows `(venv)`.
- `where python`: list every `python` on PATH in order; the first one wins.
- `pip --version`: shows which pip runs and which `site-packages` it installs into.
- `deactivate`: turn the venv off in this terminal.

## Step 3: Requirements files

- Runtime dependencies (needed to run the app) and dev dependencies (only for testing/building) live in separate files, like `dependencies` vs `devDependencies`.
- `-r other.txt` inside a requirements file includes that file, so dev = runtime + test tools with no duplication.
- Pin with `==` so every machine installs the same versions; Python has no automatic lock file like `package-lock.json`.
- `pip install` also installs sub-dependencies (pytest brings pluggy, iniconfig, ...), but only top-level packages go in the file.
- Production installs `requirements.txt` only; your machine installs `requirements-dev.txt`.

**Commands (cmd, venv active):**
- `pip install -r requirements-dev.txt`: install every package in the file (and the files it includes).
- `pip install -r requirements.txt`: install runtime packages only (what production does).
- `pip list`: show every installed package and its version, sub-dependencies included.
- `pip index versions <package>`: show the latest version available, useful for picking a pin.
- `pytest --version`: check that pytest is installed and which version.

## Step 4: Neon database

- A hosted database runs on someone else's server; your app reaches it over the internet with a connection URL.
- URL parts: `postgresql://USER:PASSWORD@HOST/DBNAME?sslmode=require`, the same idea as a `mongodb+srv://` URI.
- The URL contains the password, so it is a secret: it goes only in `.env`, never in code, chat or git.
- `sslmode=require` makes the connection encrypted; hosted databases refuse plain connections.
- A host with `-pooler` goes through a connection pooler (many short app connections share a few real ones).

**Commands (Neon SQL Editor):**
- `SELECT 1;`: the smallest query; if it returns `1`, the database is up and you are connected.
- `SELECT version();`: shows which PostgreSQL version Neon runs.

## Step 5: .env and .env.example

- `.env` holds real secrets for this machine only; it is git-ignored and never shared.
- `.env.example` lists the variable names with empty values, so anyone can see what the app needs.
- `.env` is plain `KEY=value` lines: no quotes, no spaces around `=`, one per line.
- The variable name is a contract: the code reads exactly that name, so `DB_URL` vs `DATABASE_URL` matters.
- Only an example file with no values is safe to commit; here we chose to keep both ignored.

**Commands (cmd):**
- `copy .env.example .env`: start a new `.env` from the template.
- `git check-ignore -v .env`: confirm git ignores the file and see which rule does it.
- `git status`: `.env` must never appear in the list.

## Step 6: Settings module

- `load_dotenv()` copies `.env` into the environment; `os.getenv("X")` reads it and returns `None` if missing (like `process.env.X`).
- Fail fast: check required config once at startup and stop with a clear message, instead of crashing later deep in the code.
- `if __name__ == "__main__":` runs only when the file is run directly, not when it is imported (like `require.main === module`).
- `python -m backend.core.config` runs a file as a module from the project root, so `from backend...` imports work.
- Never print or log a secret; print a harmless part (the host) to prove it loaded.

**Commands (cmd, venv active, project root):**
- `python -m backend.core.config`: run the config file as a module and print the database host.

## Step 7: Connect to PostgreSQL

- A driver (`psycopg`) is the library that speaks the database's network protocol, like `pg` or `mongoose` in Node.
- `psycopg.connect(url)` opens one real connection; whoever opens it must close it.
- `with ... as conn:` closes the connection automatically at the end of the block, even after an error (like `try/finally`).
- `conn.execute(sql).fetchone()` runs SQL and returns one row as a tuple, so `row[0]` is the first column.
- "failed to resolve host" is a DNS problem (name to IP), not a wrong password; switching DNS to 1.1.1.1 or 8.8.8.8 often fixes it.

**Commands (cmd, venv active, project root):**
- `python -m backend.db.connection`: connect to Neon and print the PostgreSQL version.
- `nslookup <host> 1.1.1.1`: check whether a host name resolves, using a public DNS server.
- `ipconfig /flushdns`: clear Windows' DNS cache after changing DNS settings.

## Step 8: Create the table

- Use `NUMERIC(10,2)` for money, never float: it stores exact decimals (Python gets a `Decimal`).
- `NOT NULL` and `CHECK (...)` make the database itself reject bad data, whatever code sends it (unlike a Mongoose schema, which only guards that one app).
- `GENERATED ALWAYS AS IDENTITY` auto-numbers ids; numbers used by failed or rolled-back inserts are skipped, so gaps are normal.
- `TIMESTAMPTZ DEFAULT now()` lets the database fill in the time; `DATE` is just a day with no time.
- `CREATE TABLE IF NOT EXISTS` makes the script safe to run again (idempotent).

**Commands (cmd, venv active, project root):**
- `python -m backend.db.schema`: create the `expenses` table (safe to repeat).

## Step 9: add_expense

- Never build SQL with f-strings: write `%s` placeholders and pass the values as a separate tuple, so psycopg sends them apart from the SQL (no SQL injection).
- `%s` is psycopg's placeholder for any type (number, text, date); it is not Python's `%` string formatting.
- `INSERT ... RETURNING id` gives back the new row's id in the same query (like `doc._id` after `Model.create()`).
- `with get_connection() as conn:` commits the transaction when the block ends normally and rolls it back on an error.
- Keep business logic (`services/`) separate from try-out scripts (`scripts/`): the app never imports scripts.

**Commands (cmd, venv active, project root):**
- `python -m scripts.try_expenses`: add one test expense and print its new id.

## Step 10: list_expenses

- psycopg returns rows as tuples by default; `row_factory=dict_row` returns dicts keyed by column name (like Mongoose documents).
- `ORDER BY date DESC, id DESC` sorts newest first; the second column breaks ties.
- `LIMIT %s` caps the rows returned, and the limit is a parameter too, never pasted into the SQL.
- A one-value parameter tuple needs a trailing comma: `(limit,)`. `(limit)` is just `limit` in brackets.
- `fetchone()` returns one row (or `None`); `fetchall()` returns a list of all rows.

**Commands (cmd, venv active, project root):**
- `python -m scripts.try_expenses`: add one expense, then print the newest 5 as dicts.

## Step 11: Money and dates in Python

- Never use float for money: `0.1 + 0.2` gives `0.30000000000000004`. `Decimal` is exact, and psycopg returns `NUMERIC` as `Decimal`.
- `json.dumps()` can't handle `Decimal` or `date`; convert them first (`str(decimal)`, `d.isoformat()`).
- Send money as a string (`"250.00"`), not a JSON number, so no float rounding happens on the way.
- ISO 8601 (`"2026-12-18"`) is the standard date format for APIs; `.isoformat()` is like JS `toISOString()`.
- `{**row, "key": new}` copies a dict and overrides some keys (like `{...row, key: v}` in JS); `[f(x) for x in xs]` is like `xs.map(f)`.

**Commands (cmd, venv active, project root):**
- `python -m scripts.try_expenses`: add one expense, then print the newest 3 as JSON.

## Step 12: get_total (no filters)

- `SUM(column)` adds a column inside the database and always returns exactly one row, so `fetchone()` is safe.
- `SUM` over zero rows is `NULL` (Python `None`), not 0: SQL treats "no rows" as "unknown".
- `COALESCE(x, 0.00)` returns the first value that isn't NULL, like `x ?? 0` in JS.
- Let the database do the math (one number comes back) instead of fetching every row and adding them in Python.
- Keep one money format everywhere: totals are strings like `"1750.00"`, the same as amounts.

**Commands (cmd, venv active, project root):**
- `python -m scripts.try_expenses`: print the total, add 250, list, print the new total.

## Step 13: get_total with filters

- Optional filters: collect fixed SQL pieces (`"category = %s"`) in one list and their values in another, then `" AND ".join(...)`.
- Building SQL text is safe only when every piece is text WE wrote; user values always go in `params`, never into the string.
- No filters means no `WHERE` at all; adding `WHERE` with nothing after it is a syntax error.
- `date >= %s` and `date <= %s` are inclusive: both end days count.
- psycopg accepts params as a list or a tuple; a list is easier when you build it step by step.

**Commands (cmd, venv active, project root):**
- `python -m scripts.try_expenses`: add a transport expense, then print totals with different filters.

## Step 14: delete_expense

- A `DELETE` (or `UPDATE`) whose `WHERE` matches nothing is not an error; it just changes 0 rows.
- `cursor.rowcount` is how many rows the last statement changed (like `deletedCount` in Mongoose or `rowCount` in `pg`).
- Return `rowcount > 0` so the caller knows if anything really happened, instead of assuming success.
- Always delete with `WHERE id = %s`: a `DELETE` without `WHERE` empties the whole table.
- `conn.execute(...)` returns the cursor, so you can read `.rowcount` or call `.fetchone()` on it.

**Commands (cmd, venv active, project root):**
- `python -m scripts.try_expenses`: add one expense, delete it (True), delete it again (False), total unchanged.

## Step 15: Validate amount

- `raise ValueError("clear message")` stops the function at once, like `throw new Error(...)` in JS.
- Validate in code for clear messages and an early stop; keep the database `CHECK` as the safety net for any code that skips it.
- Validate before opening a connection: bad input never reaches the database, and nothing gets saved.
- `Decimal(str(x))`: going through `str()` keeps `0.1` exact; `Decimal(0.1)` would copy the float's rounding error.
- `Decimal("abc")` raises `InvalidOperation`, not `ValueError`, so catch it and re-raise a clear `ValueError`.

**Commands (cmd, venv active, project root):**
- `python -c "from backend.services.expenses import add_expense; add_expense(-5, 'food', '2026-12-22')"`: should end with `ValueError: amount must be more than 0, got -5`.

## Step 16: Validate category

- Keep a fixed list in ONE place (single source of truth); validation, and later the AI tool's `enum`, read the same constant.
- A tuple `(...)` is a list that can't be changed, a good fit for constants (like `Object.freeze([...])`).
- `x in CATEGORIES` checks membership, like `CATEGORIES.includes(x)` in JS.
- Normalize before checking (`.strip().lower()`), so `" Food "` and `"food"` don't become two different categories.
- Put the allowed values in the error message: a person or an AI model can fix the input from it.

**Commands (cmd, venv active, project root):**
- `python -c "from backend.services.validation import validate_category; print(validate_category(' Food '))"`: prints `food`.
- `python -c "from backend.services.validation import validate_category; validate_category('pizza')"`: ends with a `ValueError` listing the allowed categories.

## Step 17: Validate date

- Parse, don't just check: `date.fromisoformat("2026-12-18")` turns text into a real `date`, or raises `ValueError` if it isn't one.
- Python's date rules reject impossible days (month 13, Feb 30) and know leap years; JS `new Date()` silently rolls Feb 30 over to March.
- Catch the library's low-level message and raise one clear message that says the expected format (`YYYY-MM-DD`).
- `isinstance(value, date)` checks a value's type (like `value instanceof Date` in JS).
- Return the parsed value, so the rest of the code (and the database) always gets the same clean type.

**Commands (cmd, venv active, project root):**
- `python -c "from backend.services.validation import validate_date; validate_date('2026-13-40')"`: ends with `ValueError: date must be a real day as YYYY-MM-DD`.
- `python -c "from backend.services.validation import validate_date; print(repr(validate_date('2026-12-18')))"`: prints `datetime.date(2026, 12, 18)`.

## Step 18: Test database branch

- A Neon branch is an instant copy of the database (schema + data) with its own connection URL, like a git branch for data.
- Tests must never run against real data: they create, delete and empty tables.
- One codebase, two URLs: the code stays the same, only the URL changes (`DATABASE_URL` vs `TEST_DATABASE_URL`).
- Every new setting goes into `.env.example` with an empty value, so others know the app needs it.
- A branch starts as a copy, so tests must still clean their own data before each run (coming in Step 20).

**Commands (cmd, venv active, project root):**
- `python -c "import os, psycopg; from dotenv import load_dotenv; load_dotenv(); print(psycopg.connect(os.getenv('TEST_DATABASE_URL')).info.host)"`: connect to the test branch and print its host.

## Step 19: First pytest test

- pytest finds tests by name: files `test_*.py`, functions `test_*` (like `test("...", () => {})` in Jest).
- A plain `assert a == b` is the whole check; when it fails, pytest shows both values (like `expect(a).toBe(b)`).
- `with pytest.raises(ValueError):` passes only if that error happens inside the block (like `.toThrow()`); `match=` checks the message.
- `@pytest.mark.parametrize("x", [...])` runs one test once per value, so each bad input shows up as its own result.
- Pure functions (no database, no network) are the easiest and fastest to test: 13 tests in under 0.1 s.

**Commands (cmd, venv active, project root):**
- `python -m pytest -v`: run all tests and list each one with PASSED or FAILED.
- `python -m pytest -v -k date`: run only the tests whose name contains "date".

## Step 20: Database fixture

- A fixture is setup code a test gets by naming it as a parameter (`def test_x(db):`), like an opt-in `beforeEach`.
- `conftest.py` is loaded by pytest automatically; its fixtures work in every test file without importing them.
- `monkeypatch.setattr(module, "NAME", value)` swaps a value for one test and restores it afterwards (like `jest.spyOn` + restore).
- Patch the name where it's READ: `get_connection()` reads `connection.DATABASE_URL`, so that's the one to swap.
- `TRUNCATE ... RESTART IDENTITY` empties the table and resets ids, so every test starts from the same clean state.
- Add a guard that refuses to run if the test URL is missing or equals the real one: tests delete data.

**Commands (cmd, venv active, project root):**
- `python -m pytest -v`: run all tests (database tests use the `test` branch).

## Step 21: Tests for add and list

- Arrange, Act, Assert: set up the state, call the ONE thing under test, check the result; keep the three parts visibly apart.
- A known clean start (the `db` fixture) lets you assert exact values, like "the first id is 1".
- One behavior per test, with a name that says it: when a test fails, its name tells you what broke.
- `[x] = some_list` unpacks exactly one item and fails if there are 0 or 2+; a short way to assert "exactly one".
- Test the failure path too: a rejected input must leave the database unchanged.
- Database tests are much slower than pure ones (each call opens a new connection over the network).

**Commands (cmd, venv active, project root):**
- `python -m pytest -v tests/test_expenses.py`: run only the database tests.
- `python -m pytest -q`: run everything, one dot per passing test.

## Step 22: Tests for total and delete

- Edge cases are inputs at the limits: empty table, no match, missing id, the first and last day of a range. Bugs hide there.
- Pick test data where every wrong answer gives a different number, so a broken filter can't pass by luck.
- After a delete, check what is LEFT as well as the return value: a missing `WHERE` would also return `True`.
- `assert x is True` is stricter than `assert x`: it fails if the function returns 1 or some other truthy value.
- "Nothing happened" is a result worth testing: deleting a missing id returns `False` and keeps the other rows.
- A safety guard in the test setup pays off: it stopped the tests when the test URL was the real database.

**Commands (cmd, venv active, project root):**
- `python -m pytest -v -k "total or delete"`: run only the tests whose name contains "total" or "delete".
- `python -m pytest -v`: run all 22 tests.

## Step 23a: Groq key and settings

- An API key is a password for a service: whoever has it can use your account, so it lives only in `.env`.
- Code knows only the NAME of a secret; the value is read from the environment when the program starts.
- To check a secret, print "found" or "MISSING", never the value: terminal output and logs get shared.
- Fail fast only on settings everything needs; a setting one part needs can be checked where it's used.
- `os.getenv("X") or "default"` also covers an empty `X=` line; `os.getenv("X", "default")` would return "".
- Keep the model name in config: providers retire models, and then you change one setting, not the code.

**Commands (cmd, venv active, project root):**
- `python -m backend.core.config`: show the database host, whether the Groq key was found, and the model.

## Step 23b: Groq SDK

- An SDK is a ready-made client for an HTTP API: it builds the URL, headers and JSON, and turns replies into objects.
- Underneath it's still plain HTTP: a POST with `Authorization: Bearer <key>`, like axios or fetch.
- Creating a client sends nothing; the network is used only when you call a method on it.
- Pin exact versions (`groq==1.7.0`) so every install gets the same code; an SDK update can change behavior.
- A package brings its own dependencies (`httpx`, `pydantic`, ...); list only the ones you import yourself.

**Commands (cmd, venv active, project root):**
- `pip install -r requirements-dev.txt`: install everything, runtime and dev.
- `python -c "import groq; print(groq.__version__)"`: print the installed SDK version.
- `pip show groq`: show the package's version and what it depends on.

## Step 24: First LLM call

- A chat request needs two things: a model name and a list of messages, each with a `role` and `content`.
- The reply text is at `response.choices[0].message.content`; `choices` is a list because an API can offer several answers.
- `finish_reason` says why the model stopped: `stop` = finished, `length` = cut off by the token limit, `tool_calls` = wants a tool.
- Put the LLM call behind one small function, so the rest of the app doesn't depend on one provider's SDK.
- The same question can get a different answer each time, so never test for exact reply text.
- A wrong key fails only when the request is sent (401), not when the client is created.

**Commands (cmd, venv active, project root):**
- `python -m backend.llm.client`: send "Hello" to the model and print its reply.

## Step 25: Roles and history

- The model is stateless: it remembers nothing between calls and sees only the messages in this request.
- "Memory" in a chat app is our code keeping a list and sending the whole list every time.
- `system` = our rules for the model, `user` = what the person typed, `assistant` = what the model said earlier.
- After each reply, append it as an `assistant` message, or the model won't know what it said.
- Longer history means more tokens per call: slower, more expensive, and limited by the context window.

**Commands (cmd, venv active, project root):**
- `python -m scripts.try_history`: ask "What is my name?" without and with the history.

## Step 26: System prompt with today's date

- A model has no clock: it knows today's date only if some text in the request says it.
- The provider may add hidden text: Groq gives gpt-oss a system message with a date. Don't rely on it; other models may not get one.
- Send your own date, so you control it (and its time zone). In our test the model used our date over the hidden one.
- Build the prompt in a function and call it per request; a constant would keep the date the server started on.
- Include the weekday too: it helps with "last Friday".
- If a demo "proves" something, check it can fail: put in a fake date and see if the answer changes.

**Commands (cmd, venv active, project root):**
- `python -m backend.llm.prompts`: print the system prompt and ask for yesterday's date.

## Step 27: Describe one tool

- A tool has three parts: a name, a description, and parameters written as JSON Schema.
- The model never sees your Python code, only this description of it.
- Descriptions are prompts: they tell the model when to use the tool and how to fill in each field.
- `enum` lists the allowed values, and `required` lists the fields that must be there.
- Reuse the validator's category list in the `enum`, so the two can't drift apart.
- A schema guides the model but guarantees nothing, so the service must still validate.

**Commands (cmd, venv active, project root):**
- `python -m scripts.first_tool_call`: print the `add_expense` tool schema as JSON.

## Step 28: See the tool call

- The model never runs code. It only replies "please call this function with these arguments".
- Send the descriptions with `tools=[...]`; the model decides by itself whether to use one.
- `finish_reason` is `tool_calls` when it wants a tool, and `stop` when it simply answers.
- With a tool call, `message.content` is usually `None`; the request is in `message.tool_calls` (a list).
- `arguments` is a JSON string, not a dict, so it must be parsed before use.
- Each call has an `id`, used later to match our result to the request.

**Commands (cmd, venv active, project root):**
- `python -m scripts.first_tool_call`: send "spent 250 on pizza yesterday" and print the tool call (saves nothing; replaces Step 27's schema print).

## Step 29: Run the tool once

- The model asks, our code acts: we parse the arguments and call the real function ourselves.
- `json.loads()` turns the arguments string into a dict, like `JSON.parse()` in JS.
- `add_expense(**args)` spreads the dict into named arguments, so the schema names must match the function's.
- Check the tool name first, and only run functions you know.
- Treat the model's arguments like user input: validate them before they reach the database.
- A tool with side effects runs for real every time: running the script twice saves two expenses.

**Commands (cmd, venv active, project root):**
- `python -m scripts.first_tool_call`: send the pizza message, run `add_expense`, and print the newest expenses (saves a real row each time).

## Step 30: Send the result back

- One tool round takes two LLM calls: the first asks for the tool, the second reads the result and answers.
- The order matters: system, user, assistant (with `tool_calls`), tool, then the final reply.
- Append the assistant's tool request to the history too, or the tool result has nothing to answer.
- `tool_call_id` links a result to its request, which matters when the model asks for several tools at once.
- A tool result is just text in the conversation; `json.dumps()` turns a dict into that text.
- The model knows only what the result says, so report honestly what happened, including failures.

**Commands (cmd, venv active, project root):**
- `python -m scripts.first_tool_call`: run the tool, send the result back, and print the model's final reply (saves a real row each time).

## Step 31: Text reply vs tool call

- Attaching tools doesn't force a tool call: the model chooses between answering and asking for a tool.
- Your code must handle both, so check `finish_reason` after the call, before touching `tool_calls`.
- `stop` means the text in `message.content` is the answer; `tool_calls` means there is work to do first.
- A text reply costs one LLM call; a tool round costs at least two.
- Return early for the simple case (text), so the tool code stays flat.

**Commands (cmd, venv active, project root):**
- `python -m scripts.first_tool_call`: send "hello" (text reply) and "spent 100 on tea" (tool call; saves a real row each time).

## Step 32: All tool schemas

- The list of schemas is a menu: the model can only ask for what is on it, and it sees the whole list on every call.
- An `enum` limits a field to fixed values, so the model picks from your list instead of inventing words.
- An `enum` stops invalid values, not wrong choices: "tea" can still be filed under "other".
- Leave optional arguments out of `required`; the model skips them and the function's defaults apply.
- Schema names and arguments must match the real function exactly, because we call it with `**args`.
- With several tools, descriptions matter more: they are how the model tells the tools apart.

**Commands (cmd, venv active, project root):**
- `python -m backend.agent.tools`: print the 4 tool names and their arguments (no LLM call, saves nothing).

## Step 33: Tool registry and dispatcher

- A registry is a dict from tool name to function: it turns the model's text into a real function call.
- In Python functions are values: `add_expense` is the function itself, `add_expense()` calls it.
- The registry is also a safety list: a name that isn't in it can't run, whatever the model asks for.
- Never find the function with `eval()` or `globals()[name]`; then the model could reach any code.
- A new tool needs two entries: a schema (what the model sees) and a registry line (what we run).

**Commands (cmd, venv active, project root):**
- `python -m backend.agent.tools`: print the 4 tools, then the real total through `run_tool` (only reads the database).

## Step 34: One round

- One agent round is think (the model picks a tool), act (our code runs it), observe (the model reads the result).
- The model never runs anything: your code sits in the middle and decides what really happens.
- Generic agent code knows no tool by name; the schemas and the registry do, so new tools need no change here.
- The model has no memory between calls: every call sends the whole message list again.
- One reply can contain several tool calls, so loop over them and append one result for each.
- One fixed round isn't enough when one tool needs the output of another; that is why agents loop.

**Commands (cmd, venv active, project root):**
- `python -m backend.agent.loop`: send "spent 80 on coffee" through the agent and print its reply (saves a real row each time).

## Step 35: The loop

- An agent is a loop around an LLM call: call the model, run its tools, repeat until it answers with text.
- The stop condition (a text reply) is the normal way out; the model decides when it is done.
- The safety limit is the emergency way out; your code decides, so a confused model can't loop forever.
- Each round is another API call with a longer message list, so more rounds cost more time and tokens.
- Chaining needs a loop: the second tool's arguments come from the first tool's result.
- When the limit is hit, return a clear message, never `None` or a crash.

**Commands (cmd, venv active, project root):**
- `python -m backend.agent.loop`: ask a question that needs 2 tools in a row (only reads the database).

## Step 36: History in and out

- The caller owns the conversation: the agent takes the history in, returns the longer one, and keeps nothing.
- A stateless agent is easy to test and can serve many users, because no conversation is shared inside it.
- Follow-ups like "and on transport?" only make sense when the earlier messages are sent again.
- Keep the system prompt out of the history and build it fresh each time, so today's date is never old.
- Keep the history as plain dicts, not SDK objects, so it can travel as JSON.
- Don't change the caller's list; build a new one and return it.

**Commands (cmd, venv active, project root):**
- `python -m backend.agent.loop`: ask about food, then "and on transport?" as a follow-up (only reads the database).

## Step 37: Logging

- `print` is for the user's output; logging is for the developer, with a time, a level and the file it came from.
- Levels (DEBUG, INFO, WARNING, ERROR) let you show more or less detail without touching the code that logs.
- Set up logging once, where the program starts; every other file just does `logging.getLogger(__name__)`.
- Log a tool call before running it, so a crash still shows which call caused it.
- An agent's path changes from run to run, so the log is the main way to see why it gave an answer.
- Logs can hold private data (amounts, notes), so decide what to log, and never log API keys.

**Commands (cmd, venv active, project root):**
- `python -m backend.core.logger`: show which log levels are printed (no LLM call, no database).
- `python -m backend.agent.loop`: ask two questions and follow each round in the log (only reads the database).
