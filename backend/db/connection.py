import psycopg

from backend.core.config import DATABASE_URL


def get_connection():
    """Open a new connection to PostgreSQL. The caller must close it."""
    return psycopg.connect(DATABASE_URL)  # like mongoose.connect(url), but one plain connection


if __name__ == "__main__":  # only runs with: python -m backend.db.connection
    with get_connection() as conn:  # "with" closes the connection at the end, even on errors
        row = conn.execute("SELECT version();").fetchone()  # run SQL, take the first row (a tuple)
        print(row[0])
