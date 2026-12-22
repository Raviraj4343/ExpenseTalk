from backend.db.connection import get_connection

INSERT_EXPENSE = """
INSERT INTO expenses (amount, category, note, date)
VALUES (%s, %s, %s, %s)
RETURNING id;
"""


def add_expense(amount, category, date, note=None):
    """Save one expense and return its new id."""
    with get_connection() as conn:  # leaving the block commits; an error rolls back
        # values go as a separate tuple: psycopg sends them apart from the SQL (no injection)
        row = conn.execute(INSERT_EXPENSE, (amount, category, note, date)).fetchone()
        return row[0]  # RETURNING id gives back one row: (id,)
