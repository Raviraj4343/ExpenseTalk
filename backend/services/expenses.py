from psycopg.rows import dict_row

from backend.db.connection import get_connection
from backend.services.validation import validate_amount, validate_category, validate_date

INSERT_EXPENSE = """
INSERT INTO expenses (amount, category, note, date)
VALUES (%s, %s, %s, %s)
RETURNING id;
"""

SELECT_EXPENSES = """
SELECT id, amount, category, note, date, created_at
FROM expenses
ORDER BY date DESC, id DESC  -- newest day first; id breaks ties on the same day
LIMIT %s;
"""

# SUM of no rows is NULL, so COALESCE turns NULL into 0.00. The WHERE part is added in get_total.
SELECT_TOTAL = "SELECT COALESCE(SUM(amount), 0.00) FROM expenses"

DELETE_EXPENSE = "DELETE FROM expenses WHERE id = %s;"


def add_expense(amount, category, date, note=None):
    """Save one expense and return its new id."""
    amount = validate_amount(amount)  # check BEFORE connecting: bad input never reaches the DB
    category = validate_category(category)
    date = validate_date(date)
    with get_connection() as conn:  # leaving the block commits; an error rolls back
        # values go as a separate tuple: psycopg sends them apart from the SQL (no injection)
        row = conn.execute(INSERT_EXPENSE, (amount, category, note, date)).fetchone()
        return row[0]  # RETURNING id gives back one row: (id,)


def to_dict(row):
    """Make one row JSON-friendly: Decimal and dates become strings."""
    return {
        **row,  # copy every column, then overwrite the ones JSON can't handle
        "amount": str(row["amount"]),  # Decimal('250.00') -> "250.00", exact, no float
        "date": row["date"].isoformat(),  # date(2026, 12, 18) -> "2026-12-18"
        "created_at": row["created_at"].isoformat(),  # -> "2026-12-22T11:12:10.433160+00:00"
    }


def list_expenses(limit=10):
    """Return the newest expenses as a list of JSON-friendly dicts."""
    with get_connection() as conn:
        cur = conn.cursor(row_factory=dict_row)  # rows come back as dicts, not tuples
        rows = cur.execute(SELECT_EXPENSES, (limit,)).fetchall()  # (limit,) is a 1-item tuple
        return [to_dict(row) for row in rows]  # like rows.map(toDict) in JS


def get_total(category=None, date_from=None, date_to=None):
    """Return the sum of expenses as a string, e.g. "1250.00". Every filter is optional."""
    conditions = []  # SQL pieces WE wrote, never user text
    params = []  # the values, sent separately as always
    if category:
        conditions.append("category = %s")
        params.append(category)
    if date_from:
        conditions.append("date >= %s")  # inclusive: that day counts
        params.append(date_from)
    if date_to:
        conditions.append("date <= %s")
        params.append(date_to)

    sql = SELECT_TOTAL
    if conditions:  # no filters -> no WHERE at all
        sql += " WHERE " + " AND ".join(conditions)  # like conditions.join(" AND ") in JS

    with get_connection() as conn:
        row = conn.execute(sql, params).fetchone()  # SUM always gives exactly one row
        return str(row[0])  # Decimal -> string, same as amounts in to_dict


def delete_expense(expense_id):
    """Delete one expense. Return True if it existed, False if there was no such id."""
    with get_connection() as conn:
        cur = conn.execute(DELETE_EXPENSE, (expense_id,))
        return cur.rowcount > 0  # rows changed: 1 if deleted, 0 if the id didn't exist
