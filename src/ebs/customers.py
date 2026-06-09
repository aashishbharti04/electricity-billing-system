"""Customer account management (create, delete, fetch)."""

from __future__ import annotations

import random
from dataclasses import dataclass

from .database import get_connection


@dataclass(frozen=True)
class Customer:
    account_no: int
    bank_name: str
    bank_branch: str
    name: str
    address: str
    area_code: int
    phone_no: str
    email: str
    box_id: str


def generate_account_number() -> int:
    """Return a pseudo-unique 7-digit account number."""
    return random.randrange(1_000_000, 9_999_999)


def create_customer(customer: Customer, *, owner: str | None = None) -> None:
    """Insert a new customer record."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO customers
                (account_no, owner, bank_name, bank_branch, name,
                 address, area_code, phone_no, email, box_id)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                customer.account_no,
                owner,
                customer.bank_name,
                customer.bank_branch,
                customer.name,
                customer.address,
                customer.area_code,
                customer.phone_no,
                customer.email,
                customer.box_id,
            ),
        )
        conn.commit()


def get_customer(account_no: int) -> Customer | None:
    """Fetch a single customer by account number, or ``None`` if not found."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT account_no, bank_name, bank_branch, name, address,
                   area_code, phone_no, email, box_id
            FROM customers WHERE account_no = %s
            """,
            (account_no,),
        )
        row = cursor.fetchone()
    return Customer(*row) if row else None


def delete_account(account_no: int, username: str) -> bool:
    """Delete a customer and, optionally, the owning user.

    Transactions are removed automatically via ``ON DELETE CASCADE``. Returns
    ``True`` if a customer row was actually deleted.
    """
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM customers WHERE account_no = %s", (account_no,))
        deleted = cursor.rowcount > 0
        if username:
            cursor.execute("DELETE FROM users WHERE username = %s", (username,))
        conn.commit()
    return deleted


def fetch_billing_series() -> list[tuple[int, float]]:
    """Return ``(account_no, total_amount)`` pairs for charting/reporting."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT account_no, total_amount FROM transactions ORDER BY account_no")
        return [(int(acc), float(total)) for acc, total in cursor.fetchall()]


def fetch_transactions(account_no: int) -> list[tuple]:
    """Return all transaction rows for an account."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT units, billed_on, base_amount, fine, gst, total_amount, paid
            FROM transactions WHERE account_no = %s ORDER BY billed_on
            """,
            (account_no,),
        )
        return cursor.fetchall()
