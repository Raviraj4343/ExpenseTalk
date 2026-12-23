import os

from backend.db import connection
from backend.services.expenses import list_expenses


def test_db_fixture_uses_empty_test_branch(db):  # naming "db" runs the fixture first
    assert connection.DATABASE_URL == os.getenv("TEST_DATABASE_URL")
    assert list_expenses() == []
