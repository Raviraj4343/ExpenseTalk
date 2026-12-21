from backend.db.connection import get_connection

CREATE_EXPENSES = """
CREATE TABLE IF NOT EXISTS expenses (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,  -- auto 1, 2, 3...
    amount      NUMERIC(10, 2) NOT NULL CHECK (amount > 0),       -- exact money, 2 decimals
    category    TEXT NOT NULL,
    note        TEXT,                                             -- optional, may be NULL
    date        DATE NOT NULL,                                    -- the day you spent it
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()                -- filled in by the database
);
"""


def create_table():
    """Create the expenses table if it doesn't exist yet. Safe to run many times."""
    with get_connection() as conn:  # leaving the "with" block commits the change
        conn.execute(CREATE_EXPENSES)


if __name__ == "__main__":  # only runs with: python -m backend.db.schema
    create_table()
    print("Table 'expenses' is ready.")
