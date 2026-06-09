"""User registration and authentication."""

from __future__ import annotations

from .database import get_connection
from .security import hash_password, verify_password


def username_exists(username: str) -> bool:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM users WHERE username = %s LIMIT 1", (username,))
        return cursor.fetchone() is not None


def register_user(username: str, password: str) -> None:
    """Create a new user with a securely hashed password.

    Raises ``ValueError`` if the username is taken or inputs are invalid.
    """
    username = username.strip()
    if not username:
        raise ValueError("Username must not be empty.")
    if len(password) < 4:
        raise ValueError("Password must be at least 4 characters long.")
    if username_exists(username):
        raise ValueError(f"Username {username!r} is already registered.")

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
            (username, hash_password(password)),
        )
        conn.commit()


def authenticate(username: str, password: str) -> bool:
    """Return ``True`` if the credentials are valid."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT password_hash FROM users WHERE username = %s",
            (username.strip(),),
        )
        row = cursor.fetchone()
    if row is None:
        return False
    return verify_password(password, row[0])
