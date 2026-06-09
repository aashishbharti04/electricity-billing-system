"""Billing calculations and transaction persistence.

The core tariff maths lives in :func:`compute_bill`, a pure function with no I/O,
so it can be unit-tested in isolation (see ``tests/test_billing.py``).
"""

from __future__ import annotations

import datetime as dt
import random
from dataclasses import dataclass

from .config import BILLING
from .database import get_connection


@dataclass(frozen=True)
class Bill:
    """An itemised electricity bill."""

    units: int
    base_amount: float
    fine: float
    gst: float
    total_amount: float
    overdue_days: int

    @property
    def is_overdue(self) -> bool:
        return self.overdue_days > 0


def compute_bill(
    units: int,
    *,
    billed_on: dt.date,
    due_date: dt.date,
    unit_rate: float = BILLING.unit_rate,
    fine_per_day: float = BILLING.fine_per_day,
    gst_rate: float = BILLING.gst_rate,
) -> Bill:
    """Compute an itemised bill.

    Replicates the original tariff logic (per-unit charge, per-day late fine,
    and GST on the total) but fixes the original bugs where a ``timedelta`` was
    multiplied directly and GST was applied inconsistently.
    """
    if units < 0:
        raise ValueError("Units consumed cannot be negative.")

    base_amount = round(units * unit_rate, 2)
    overdue_days = max((billed_on - due_date).days, 0)
    fine = round(overdue_days * fine_per_day, 2)
    taxable = base_amount + fine
    gst = round(taxable * gst_rate, 2)
    total = round(taxable + gst, 2)
    return Bill(
        units=units,
        base_amount=base_amount,
        fine=fine,
        gst=gst,
        total_amount=total,
        overdue_days=overdue_days,
    )


def meter_reading(*, low: int = 0, high: int = 100) -> int:
    """Simulate a meter reading (units consumed since the last bill)."""
    return random.randint(low, high)


def has_outstanding_bill(account_no: int) -> bool:
    """Return ``True`` if the account has an unpaid transaction."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT 1 FROM transactions WHERE account_no = %s AND paid = 0 LIMIT 1",
            (account_no,),
        )
        return cursor.fetchone() is not None


def record_transaction(account_no: int, bill: Bill, *, billed_on: dt.date, paid: bool) -> None:
    """Persist a computed bill as a transaction row."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO transactions
                (account_no, units, billed_on, base_amount, fine, gst, total_amount, paid)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                account_no,
                bill.units,
                billed_on,
                bill.base_amount,
                bill.fine,
                bill.gst,
                bill.total_amount,
                1 if paid else 0,
            ),
        )
        conn.commit()
