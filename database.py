import os

import psycopg
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    """Open a PostgreSQL connection using DATABASE_URL from the environment."""
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL is not configured. Copy .env.example to .env and set your PostgreSQL connection string.")
    return psycopg.connect(database_url, connect_timeout=5)


def check_database_connection():
    """Return basic connection metadata without changing database contents."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT current_database(), version()")
            database, version = cur.fetchone()
    return {"database": database, "version": version}
