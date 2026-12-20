"""Small MySQL access layer for the Student Database Management System."""

from contextlib import contextmanager
from typing import Any, Dict, Iterator, List, Optional, Sequence, Tuple

import mysql.connector
from dotenv import load_dotenv
import os


load_dotenv()


def _connection_options() -> Dict[str, Any]:
    required = ("DB_HOST", "DB_USER", "DB_NAME")
    missing = [name for name in required if not os.getenv(name)]
    if missing:
        raise RuntimeError(
            "Database configuration is incomplete. Set " + ", ".join(missing)
            + " in your .env file."
        )
    return {
        "host": os.getenv("DB_HOST"),
        "port": int(os.getenv("DB_PORT", "3306")),
        "user": os.getenv("DB_USER"),
        "password": os.getenv("DB_PASSWORD", ""),
        "database": os.getenv("DB_NAME", "student_management"),
        "connection_timeout": 5,
    }


@contextmanager
def connection() -> Iterator[Any]:
    """Yield a short-lived connection and always close it."""
    conn = mysql.connector.connect(**_connection_options())
    try:
        yield conn
    finally:
        conn.close()


def fetch_all(sql: str, params: Sequence[Any] = ()) -> List[Dict[str, Any]]:
    with connection() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(sql, params)
            return list(cursor.fetchall())
        finally:
            cursor.close()


def execute(sql: str, params: Sequence[Any] = ()) -> int:
    with connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, params)
            conn.commit()
            return cursor.rowcount
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
