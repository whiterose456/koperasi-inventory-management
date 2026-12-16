import os
import re
from typing import Any

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row

load_dotenv()

_SCHEMA_PATTERN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def get_schema() -> str:
    """Return the configured PostgreSQL schema name, validated as a safe identifier."""
    schema = os.getenv("DB_SCHEMA", "unf").strip()
    if not _SCHEMA_PATTERN.match(schema):
        raise ValueError(f"Invalid DB_SCHEMA identifier: {schema!r}")
    return schema


def get_connection() -> psycopg.Connection[Any]:
    """Open a PostgreSQL connection using DATABASE_URL or DB_* environment variables."""
    schema = get_schema()
    database_url = os.getenv("DATABASE_URL")
    if database_url:
        return psycopg.connect(
            database_url,
            connect_timeout=5,
            options=f"-c search_path={schema},public",
        )

    host = os.getenv("DB_HOST")
    port = os.getenv("DB_PORT", "5432")
    dbname = os.getenv("DB_NAME")
    user = os.getenv("DB_USER")
    password = os.getenv("DB_PASSWORD")

    if not all([host, dbname, user, password]):
        raise RuntimeError(
            "Database configuration missing. Set DATABASE_URL or DB_HOST, DB_NAME, DB_USER, DB_PASSWORD in .env."
        )

    return psycopg.connect(
        host=host,
        port=int(port),
        dbname=dbname,
        user=user,
        password=password,
        connect_timeout=5,
        options=f"-c search_path={schema},public",
    )


def check_database_connection() -> dict[str, Any]:
    """Return basic connection metadata and table counts without changing database contents."""
    schema = get_schema()
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute("SELECT current_database() AS database, current_schema() AS schema, version() AS version")
            info = cur.fetchone()
            cur.execute(
                """
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = %s
                ORDER BY table_name
                """,
                (schema,),
            )
            tables = [row["table_name"] for row in cur.fetchall()]
    return {
        "database": info["database"],
        "schema": info["schema"],
        "version": info["version"],
        "tables": tables,
    }
