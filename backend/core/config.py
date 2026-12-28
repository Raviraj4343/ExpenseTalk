import os
from urllib.parse import urlparse

from dotenv import load_dotenv

load_dotenv()  # copy KEY=value lines from .env into os.environ (like require('dotenv').config())

DATABASE_URL = os.getenv("DATABASE_URL")  # None if missing, like process.env.X being undefined

if not DATABASE_URL:  # fail fast: stop at startup, not later inside a query
    raise RuntimeError("DATABASE_URL is missing. Copy .env.example to .env and fill it in.")

# No fail-fast here: the database code and tests work without a key. Only the LLM needs it.
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL") or "openai/gpt-oss-20b"  # default, like process.env.X || "..."


if __name__ == "__main__":  # only runs with: python -m backend.core.config
    print("Database host:", urlparse(DATABASE_URL).hostname)  # host only, never the password
    print("Groq API key:", "found" if GROQ_API_KEY else "MISSING")  # never print the key itself
    print("Groq model:", GROQ_MODEL)
