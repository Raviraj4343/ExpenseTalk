from psycopg.rows import dict_row

from backend.db.connection import get_connection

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

# SUM of no rows is NULL, so COALESCE turns NULL into 0.00
SELECT_TOTAL = "SELECT COALESCE(SUM(amount), 0.00) FROM expenses;"


def add_expense(amount, category, date, note=None):
    """Save one expense and return its new id."""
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


def get_total():
    """Return the sum of all expenses as a string, e.g. "1250.00"."""
    with get_connection() as conn:
        row = conn.execute(SELECT_TOTAL).fetchone()  # SUM always gives exactly one row
        return str(row[0])  # Decimal -> string, same as amounts in to_dict
