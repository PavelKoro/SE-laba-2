import os
import sqlite3
from pathlib import Path
from typing import Optional

DB_FILE = Path(os.getenv("DB_FILE", Path(__file__).resolve().parent.parent / "app.db"))

def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_FILE)
    connection.row_factory = sqlite3.Row
    return connection

def init_db() -> None:
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                login TEXT NOT NULL UNIQUE,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('user', 'admin'))
            )
            """
        )
        connection.commit()


def serialize_user(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "login": row["login"],
        "first_name": row["first_name"],
        "last_name": row["last_name"],
        "email": row["email"],
        "role": row["role"],
    }


def get_user_with_password_by_login(login: str) -> Optional[dict]:
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT id, login, first_name, last_name, email, password_hash, role
            FROM users
            WHERE login = ?
            """,
            (login,),
        ).fetchone()

    if row is None:
        return None

    return {
        "id": row["id"],
        "login": row["login"],
        "first_name": row["first_name"],
        "last_name": row["last_name"],
        "email": row["email"],
        "password_hash": row["password_hash"],
        "role": row["role"],
    }


def find_user_by_login(login: str) -> Optional[dict]:
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT id, login, first_name, last_name, email, role
            FROM users
            WHERE login = ?
            """,
            (login,),
        ).fetchone()

    if row is None:
        return None

    return serialize_user(row)


def create_user(login: str, first_name: str, last_name: str, email: str, password_hash: str, role: str) -> dict:
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO users (login, first_name, last_name, email, password_hash, role)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (login, first_name, last_name, email, password_hash, role),
        )
        connection.commit()
        user_id = cursor.lastrowid

    return {
        "id": user_id,
        "login": login,
        "first_name": first_name,
        "last_name": last_name,
        "email": email,
        "role": role,
    }