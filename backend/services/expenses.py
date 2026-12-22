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


def add_expense(amount, category, date, note=None):
    """Save one expense and return its new id."""
    with get_connection() as conn:  # leaving the block commits; an error rolls back
        # values go as a separate tuple: psycopg sends them apart from the SQL (no injection)
        row = conn.execute(INSERT_EXPENSE, (amount, category, note, date)).fetchone()
        return row[0]  # RETURNING id gives back one row: (id,)


def list_expenses(limit=10):
    """Return the newest expenses as a list of dicts."""
    with get_connection() as conn:
        cur = conn.cursor(row_factory=dict_row)  # rows come back as dicts, not tuples
        return cur.execute(SELECT_EXPENSES, (limit,)).fetchall()  # (limit,) is a 1-item tuple
