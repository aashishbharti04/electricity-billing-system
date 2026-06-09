"""Database connection management and schema setup.

Centralises all MySQL access. Provides:
- a context-managed connection,
- idempotent schema creation (``CREATE TABLE IF NOT EXISTS``),
- automatic creation of the target database if it does not yet exist.

All callers must use parameterised queries (``%s`` placeholders) — never string
formatting — to prevent SQL injection.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager

import mysql.connector as mysql
from mysql.connector.connection import MySQLConnection

from .config import DB


class DatabaseError(RuntimeError):
    """Raised when the database cannot be reached or a query fails fatally."""


def _connect(*, database: str | None) -> MySQLConnection:
    """Open a raw connection, optionally without selecting a database."""
    try:
        return mysql.connect(
            host=DB.host,
            port=DB.port,
            user=DB.user,
            password=DB.password,
            database=database,
            autocommit=False,
        )
    except mysql.Error as exc:  # pragma: no cover - needs a live server.
        raise DatabaseError(
            f"Could not connect to MySQL at {DB.host}:{DB.port} as {DB.user!r}. "
            "Check your .env settings and that the server is running."
        ) from exc


def ensure_database() -> None:
    """Create the configured database if it does not already exist."""
    conn = _connect(database=None)
    try:
        cursor = conn.cursor()
        # Database identifiers cannot be parameterised; DB.database comes from
        # trusted local configuration, not user input.
        cursor.execute(
            f"CREATE DATABASE IF NOT EXISTS `{DB.database}` "
            "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        )
        conn.commit()
    finally:
        conn.close()


@contextmanager
def get_connection() -> Iterator[MySQLConnection]:
    """Yield a live connection, guaranteeing it is closed afterwards."""
    conn = _connect(database=DB.database)
    try:
        yield conn
    finally:
        if conn.is_connected():
            conn.close()


SCHEMA_STATEMENTS = (
    """
    CREATE TABLE IF NOT EXISTS users (
        username VARCHAR(100) PRIMARY KEY,
        password_hash VARCHAR(255) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    ) ENGINE=InnoDB
    """,
    """
    CREATE TABLE IF NOT EXISTS customers (
        account_no   BIGINT PRIMARY KEY,
        owner        VARCHAR(100),
        bank_name    VARCHAR(50),
        bank_branch  VARCHAR(50),
        name         VARCHAR(100) NOT NULL,
        address      VARCHAR(255),
        area_code    INT,
        phone_no     VARCHAR(20),
        email        VARCHAR(255),
        box_id       VARCHAR(50),
        created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        CONSTRAINT fk_customer_user FOREIGN KEY (owner)
            REFERENCES users(username) ON DELETE SET NULL
    ) ENGINE=InnoDB
    """,
    """
    CREATE TABLE IF NOT EXISTS transactions (
        id            BIGINT AUTO_INCREMENT PRIMARY KEY,
        account_no    BIGINT NOT NULL,
        units         INT NOT NULL,
        billed_on     DATE NOT NULL,
        base_amount   DECIMAL(12,2) NOT NULL,
        fine          DECIMAL(12,2) NOT NULL DEFAULT 0,
        gst           DECIMAL(12,2) NOT NULL DEFAULT 0,
        total_amount  DECIMAL(12,2) NOT NULL,
        paid          TINYINT(1) NOT NULL DEFAULT 0,
        created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        CONSTRAINT fk_txn_customer FOREIGN KEY (account_no)
            REFERENCES customers(account_no) ON DELETE CASCADE
    ) ENGINE=InnoDB
    """,
)


def init_schema() -> None:
    """Create the database and all tables if they do not already exist."""
    ensure_database()
    with get_connection() as conn:
        cursor = conn.cursor()
        for statement in SCHEMA_STATEMENTS:
            cursor.execute(statement)
        conn.commit()
