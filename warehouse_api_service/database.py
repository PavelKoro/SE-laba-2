import os
import sqlite3
from pathlib import Path
from typing import Optional

DB_FILE = Path(os.getenv("DB_FILE", Path(__file__).resolve().parent.parent / "app.db"))

def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_FILE)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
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
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS products (
                owner_id INTEGER NOT NULL,
                id INTEGER NOT NULL,
                name TEXT NOT NULL,
                quantity INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (owner_id, id),
                UNIQUE (owner_id, name),
                FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE CASCADE
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS receipt_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                owner_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                time TEXT NOT NULL,
                FOREIGN KEY (owner_id, product_id)
                    REFERENCES products(owner_id, id)
                    ON DELETE CASCADE
            )
            """
        )
        connection.commit()


def create_product(owner_id: int, product_id: int, name: str) -> dict:
    with get_connection() as connection:
        connection.execute(
            "INSERT INTO products (owner_id, id, name, quantity) VALUES (?, ?, ?, 0)",
            (owner_id, product_id, name),
        )
        connection.commit()

    return {
        "id": product_id,
        "name": name,
        "quantity": 0,
        "receipt_history": [],
    }


def get_product_by_name_for_user(owner_id: int, name: str) -> Optional[dict]:
    with get_connection() as connection:
        product_row = connection.execute(
            "SELECT owner_id, id, name, quantity FROM products WHERE owner_id = ? AND name = ?",
            (owner_id, name),
        ).fetchone()

        if product_row is None:
            return None

        receipt_rows = connection.execute(
            """
            SELECT name, quantity, time
            FROM receipt_history
            WHERE owner_id = ? AND product_id = ?
            ORDER BY id ASC
            """,
            (owner_id, product_row["id"]),
        ).fetchall()

    return {
        "id": product_row["id"],
        "name": product_row["name"],
        "quantity": product_row["quantity"],
        "receipt_history": [
            {"name": row["name"], "quantity": row["quantity"], "time": row["time"]}
            for row in receipt_rows
        ],
    }


def get_product_by_id_for_user(owner_id: int, product_id: int) -> Optional[dict]:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT owner_id, id, name, quantity FROM products WHERE owner_id = ? AND id = ?",
            (owner_id, product_id),
        ).fetchone()

    if row is None:
        return None

    return {
        "id": row["id"],
        "name": row["name"],
        "quantity": row["quantity"],
    }


def get_balances_for_user(owner_id: int) -> list[dict]:
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT id, name, quantity FROM products WHERE owner_id = ? ORDER BY id ASC",
            (owner_id,),
        ).fetchall()

    return [{"id": row["id"], "name": row["name"], "quantity": row["quantity"]} for row in rows]


def create_receipt_for_user(owner_id: int, product_name: str, quantity: int, current_time: str) -> dict:
    with get_connection() as connection:
        product_row = connection.execute(
            "SELECT id, name, quantity FROM products WHERE owner_id = ? AND name = ?",
            (owner_id, product_name),
        ).fetchone()

        if product_row is None:
            raise ValueError("NOT_FOUND")

        new_quantity = product_row["quantity"] + quantity
        connection.execute(
            "UPDATE products SET quantity = ? WHERE owner_id = ? AND id = ?",
            (new_quantity, owner_id, product_row["id"]),
        )
        connection.execute(
            """
            INSERT INTO receipt_history (owner_id, product_id, name, quantity, time)
            VALUES (?, ?, ?, ?, ?)
            """,
            (owner_id, product_row["id"], product_name, quantity, current_time),
        )
        connection.commit()

    receipt_item = {
        "name": product_name,
        "quantity": quantity,
        "time": current_time,
    }

    return {
        "receipt": receipt_item,
        "current_quantity": new_quantity,
    }


def get_receipt_history_for_user(owner_id: int) -> list[dict]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT name, quantity, time
            FROM receipt_history
            WHERE owner_id = ?
            ORDER BY id ASC
            """,
            (owner_id,),
        ).fetchall()

    return [{"name": row["name"], "quantity": row["quantity"], "time": row["time"]} for row in rows]


def write_off_product_for_user(owner_id: int, product_name: str, quantity: int) -> dict:
    with get_connection() as connection:
        product_row = connection.execute(
            "SELECT id, name, quantity FROM products WHERE owner_id = ? AND name = ?",
            (owner_id, product_name),
        ).fetchone()

        if product_row is None:
            raise ValueError("NOT_FOUND")

        current_quantity = product_row["quantity"]
        if current_quantity == 0:
            raise ValueError("EMPTY_STOCK")
        if current_quantity < quantity:
            raise ValueError("INSUFFICIENT_STOCK")

        new_quantity = current_quantity - quantity
        connection.execute(
            "UPDATE products SET quantity = ? WHERE owner_id = ? AND id = ?",
            (new_quantity, owner_id, product_row["id"]),
        )
        connection.commit()

    return {
        "written_off_quantity": quantity,
        "current_quantity": new_quantity,
    }