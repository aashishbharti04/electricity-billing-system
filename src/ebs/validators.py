"""Lightweight input validators (no third-party dependency).

Pure functions that raise ``ValueError`` with a friendly message on bad input,
so they are easy to unit-test and reuse across the CLI.
"""

from __future__ import annotations

import re

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_PHONE_RE = re.compile(r"^\+?\d{7,15}$")


def validate_email(value: str) -> str:
    value = value.strip()
    if not _EMAIL_RE.match(value):
        raise ValueError("Please enter a valid email address (e.g. name@example.com).")
    return value


def validate_phone(value: str) -> str:
    value = value.strip().replace(" ", "")
    if not _PHONE_RE.match(value):
        raise ValueError("Phone number must be 7-15 digits, optionally starting with '+'.")
    return value


def validate_pincode(value: str) -> int:
    value = value.strip()
    if not (value.isdigit() and 4 <= len(value) <= 8):
        raise ValueError("Area PIN code must be 4-8 digits.")
    return int(value)


def validate_non_empty(value: str, field: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError(f"{field} must not be empty.")
    return value
