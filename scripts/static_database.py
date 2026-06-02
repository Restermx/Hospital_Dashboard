from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any


DB_PATH: Path | None = None


def set_database_path(path: str | Path) -> None:
    global DB_PATH
    candidate = Path(path).expanduser().resolve()
    if not candidate.is_file():
        raise FileNotFoundError(f"SQLite warehouse not found: {candidate}")
    DB_PATH = candidate


def get_connection() -> sqlite3.Connection:
    if DB_PATH is None:
        raise RuntimeError("SQLite warehouse path has not been configured.")

    connection = sqlite3.connect(f"{DB_PATH.as_uri()}?mode=ro", uri=True)
    connection.row_factory = sqlite3.Row
    return connection


def fetch_all(query: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
    with get_connection() as connection:
        rows = connection.execute(query, params).fetchall()
    return [dict(row) for row in rows]


def fetch_one(query: str, params: tuple[Any, ...] = ()) -> dict[str, Any] | None:
    with get_connection() as connection:
        row = connection.execute(query, params).fetchone()
    return dict(row) if row else None
