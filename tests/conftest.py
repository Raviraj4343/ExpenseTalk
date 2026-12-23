import os

import pytest

from backend.core.config import DATABASE_URL  # importing config also runs load_dotenv()
from backend.db import connection
from backend.db.schema import create_table

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")


# pytest loads conftest.py by itself. A test gets this fixture by naming it: def test_x(db):
@pytest.fixture
def db(monkeypatch):
    """Point every get_connection() at the test branch, with an empty expenses table."""
    if not TEST_DATABASE_URL or TEST_DATABASE_URL == DATABASE_URL:  # never touch real data
        pytest.fail("Set TEST_DATABASE_URL in .env to the Neon 'test' branch (not the main URL).")

    # swap the URL that get_connection() reads, for this test only; undone automatically after
    monkeypatch.setattr(connection, "DATABASE_URL", TEST_DATABASE_URL)

    create_table()  # safe to repeat (IF NOT EXISTS)
    with connection.get_connection() as conn:
        conn.execute("TRUNCATE expenses RESTART IDENTITY;")  # empty table, ids start at 1 again
