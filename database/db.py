import os
import sqlite3
from typing import Any, Iterable, Optional

from config import DATABASE_PATH


def ensure_database_directory() -> None:
    db_dir = os.path.dirname(DATABASE_PATH)
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)


def get_connection() -> sqlite3.Connection:
    ensure_database_directory()
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def execute_query(
    query: str,
    params: Optional[Iterable[Any]] = None,
    commit: bool = False
) -> sqlite3.Cursor:
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(query, params or [])
    if commit:
        connection.commit()
    return cursor


def fetch_all(query: str, params: Optional[Iterable[Any]] = None) -> list[sqlite3.Row]:
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(query, params or [])
    rows = cursor.fetchall()
    connection.close()
    return rows


def fetch_one(query: str, params: Optional[Iterable[Any]] = None) -> Optional[sqlite3.Row]:
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(query, params or [])
    row = cursor.fetchone()
    connection.close()
    return row


def execute_and_commit(query: str, params: Optional[Iterable[Any]] = None) -> None:
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(query, params or [])
    connection.commit()
    connection.close()