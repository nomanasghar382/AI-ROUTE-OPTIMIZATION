from __future__ import annotations

import hashlib
import hmac
import os
import sqlite3
from pathlib import Path
from typing import Iterable

DATABASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = DATABASE_DIR / "route_history.db"


def get_connection() -> sqlite3.Connection:
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def _hash_password(password: str, salt: bytes | None = None) -> tuple[str, str]:
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 120_000)
    return salt.hex(), digest.hex()


def _add_column(connection: sqlite3.Connection, table: str, column: str, definition: str) -> None:
    columns = {row["name"] for row in connection.execute(f"PRAGMA table_info({table})")}
    if column not in columns:
        connection.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")


def initialize_database() -> None:
    with get_connection() as connection:
        connection.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                username TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_salt TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                email TEXT NOT NULL DEFAULT '',
                role TEXT NOT NULL DEFAULT 'user',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        _add_column(connection, "users", "email", "TEXT NOT NULL DEFAULT ''")
        _add_column(connection, "users", "role", "TEXT NOT NULL DEFAULT 'user'")

        connection.execute('''
            CREATE TABLE IF NOT EXISTS route_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                source_city TEXT NOT NULL,
                destination_city TEXT NOT NULL,
                algorithm TEXT NOT NULL,
                road_type TEXT NOT NULL,
                distance_km REAL NOT NULL,
                explored_nodes INTEGER NOT NULL,
                execution_time_ms REAL NOT NULL,
                fuel_litres REAL NOT NULL,
                total_cost_pkr REAL NOT NULL,
                route_text TEXT NOT NULL,
                searched_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')
        _add_column(connection, "route_history", "user_id", "INTEGER")
        connection.commit()


def create_user(full_name: str, username: str, password: str, email: str = "") -> int:
    full_name, username, email = full_name.strip(), username.strip(), email.strip()
    if len(full_name) < 2:
        raise ValueError("Please enter your complete name.")
    if len(username) < 3:
        raise ValueError("Username must contain at least 3 characters.")
    if len(password) < 6:
        raise ValueError("Password must contain at least 6 characters.")
    if email and "@" not in email:
        raise ValueError("Please enter a valid email address.")
    salt, password_hash = _hash_password(password)
    try:
        with get_connection() as connection:
            users_count = connection.execute("SELECT COUNT(*) FROM users").fetchone()[0]
            role = "admin" if users_count == 0 else "user"
            cursor = connection.execute(
                "INSERT INTO users (full_name, username, password_salt, password_hash, email, role) VALUES (?, ?, ?, ?, ?, ?)",
                (full_name, username, salt, password_hash, email, role),
            )
            connection.commit()
            return int(cursor.lastrowid)
    except sqlite3.IntegrityError as error:
        raise ValueError("This username is already registered.") from error


def authenticate_user(username: str, password: str):
    with get_connection() as connection:
        row = connection.execute(
            "SELECT id, full_name, username, email, role, password_salt, password_hash FROM users WHERE username = ?",
            (username.strip(),),
        ).fetchone()
    if row is None:
        return None
    _, candidate_hash = _hash_password(password, bytes.fromhex(row["password_salt"]))
    if not hmac.compare_digest(candidate_hash, row["password_hash"]):
        return None
    return dict(row)


def update_user_profile(user_id: int, full_name: str, email: str) -> None:
    full_name, email = full_name.strip(), email.strip()
    if len(full_name) < 2:
        raise ValueError("Please enter your complete name.")
    if email and "@" not in email:
        raise ValueError("Please enter a valid email address.")
    with get_connection() as connection:
        connection.execute("UPDATE users SET full_name = ?, email = ? WHERE id = ?", (full_name, email, user_id))
        connection.commit()


def change_password(user_id: int, old_password: str, new_password: str) -> None:
    with get_connection() as connection:
        row = connection.execute("SELECT password_salt, password_hash FROM users WHERE id = ?", (user_id,)).fetchone()
        if row is None:
            raise ValueError("User account was not found.")
        _, candidate = _hash_password(old_password, bytes.fromhex(row["password_salt"]))
        if not hmac.compare_digest(candidate, row["password_hash"]):
            raise ValueError("Current password is incorrect.")
        if len(new_password) < 6:
            raise ValueError("New password must contain at least 6 characters.")
        salt, digest = _hash_password(new_password)
        connection.execute("UPDATE users SET password_salt = ?, password_hash = ? WHERE id = ?", (salt, digest, user_id))
        connection.commit()


def save_route_search(source_city: str, destination_city: str, algorithm: str,
                      road_type: str, distance_km: float, explored_nodes: int,
                      execution_time_ms: float, fuel_litres: float,
                      total_cost_pkr: float, route: Iterable[str], user_id: int | None = None) -> None:
    route_text = " -> ".join(route)
    with get_connection() as connection:
        connection.execute('''
            INSERT INTO route_history (
                user_id, source_city, destination_city, algorithm, road_type,
                distance_km, explored_nodes, execution_time_ms,
                fuel_litres, total_cost_pkr, route_text
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, source_city, destination_city, algorithm, road_type,
              float(distance_km), int(explored_nodes), float(execution_time_ms),
              float(fuel_litres), float(total_cost_pkr), route_text))
        connection.commit()


def fetch_route_history(limit: int = 500, user_id: int | None = None, search: str = ""):
    query = '''SELECT id, source_city, destination_city, algorithm, road_type,
                      distance_km, explored_nodes, execution_time_ms,
                      fuel_litres, total_cost_pkr, route_text, searched_at
               FROM route_history'''
    clauses, params = [], []
    if user_id is not None:
        clauses.append("user_id = ?")
        params.append(int(user_id))
    if search.strip():
        term = f"%{search.strip()}%"
        clauses.append("(source_city LIKE ? OR destination_city LIKE ? OR algorithm LIKE ? OR road_type LIKE ? OR route_text LIKE ?)")
        params.extend([term] * 5)
    if clauses:
        query += " WHERE " + " AND ".join(clauses)
    query += " ORDER BY id DESC LIMIT ?"
    params.append(int(limit))
    with get_connection() as connection:
        return connection.execute(query, params).fetchall()


def delete_route_history(history_id: int, user_id: int | None = None) -> None:
    with get_connection() as connection:
        if user_id is None:
            connection.execute("DELETE FROM route_history WHERE id = ?", (history_id,))
        else:
            connection.execute("DELETE FROM route_history WHERE id = ? AND user_id = ?", (history_id, user_id))
        connection.commit()


def clear_route_history(user_id: int | None = None) -> None:
    with get_connection() as connection:
        if user_id is None:
            connection.execute("DELETE FROM route_history")
        else:
            connection.execute("DELETE FROM route_history WHERE user_id = ?", (int(user_id),))
        connection.commit()


def get_user_statistics(user_id: int):
    with get_connection() as connection:
        total = connection.execute("SELECT COUNT(*) FROM route_history WHERE user_id = ?", (user_id,)).fetchone()[0]
        road = connection.execute("SELECT road_type, COUNT(*) c FROM route_history WHERE user_id = ? GROUP BY road_type ORDER BY c DESC LIMIT 1", (user_id,)).fetchone()
        algorithm = connection.execute("SELECT algorithm, COUNT(*) c FROM route_history WHERE user_id = ? GROUP BY algorithm ORDER BY c DESC LIMIT 1", (user_id,)).fetchone()
    return {
        "total_searches": total,
        "favorite_road": road["road_type"] if road else "-",
        "favorite_algorithm": algorithm["algorithm"] if algorithm else "-",
    }


def list_users():
    with get_connection() as connection:
        return connection.execute('''
            SELECT u.id, u.full_name, u.username, u.email, u.role, u.created_at,
                   COUNT(r.id) AS searches
            FROM users u LEFT JOIN route_history r ON r.user_id = u.id
            GROUP BY u.id ORDER BY u.id
        ''').fetchall()


def set_user_role(user_id: int, role: str) -> None:
    if role not in {"user", "admin"}:
        raise ValueError("Invalid role.")
    with get_connection() as connection:
        connection.execute("UPDATE users SET role = ? WHERE id = ?", (role, user_id))
        connection.commit()


def delete_user(user_id: int) -> None:
    with get_connection() as connection:
        connection.execute("DELETE FROM users WHERE id = ?", (user_id,))
        connection.commit()
