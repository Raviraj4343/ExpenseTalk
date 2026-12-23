import os

import pytest

from backend.db import connection
from backend.services.expenses import add_expense, list_expenses


def test_db_fixture_uses_empty_test_branch(db):  # naming "db" runs the fixture first
    assert connection.DATABASE_URL == os.getenv("TEST_DATABASE_URL")
    assert list_expenses() == []


def test_add_returns_first_id(db):
    new_id = add_expense(250, "food", "2026-12-18")  # act (arrange = the empty table from db)
    assert new_id == 1  # RESTART IDENTITY makes the first id 1


def test_added_expense_is_listed(db):
    add_expense(250, " Food ", "2026-12-18", note="lunch")  # arrange + act

    [expense] = list_expenses()  # unpack: fails if there isn't exactly one row

    assert expense["amount"] == "250.00"
    assert expense["category"] == "food"  # cleaned by validate_category
    assert expense["date"] == "2026-12-18"
    assert expense["note"] == "lunch"


def test_list_is_newest_first_and_limited(db):
    add_expense(100, "transport", "2026-12-01")  # arrange: three days, added out of order
    add_expense(300, "bills", "2026-12-20")
    add_expense(200, "food", "2026-12-10")

    expenses = list_expenses(limit=2)  # act

    assert [e["date"] for e in expenses] == ["2026-12-20", "2026-12-10"]  # assert


def test_bad_expense_saves_nothing(db):
    with pytest.raises(ValueError):
        add_expense(-5, "food", "2026-12-18")
    assert list_expenses() == []  # nothing reached the database
