"""Application configuration.

All configuration is sourced from environment variables so that no secrets
(database passwords, hosts, etc.) are ever hard-coded in source control.
A local ``.env`` file is loaded automatically when present (see ``.env.example``).
"""

from __future__ import annotations

import os
from dataclasses import dataclass

try:  # Optional dependency: load a local .env file if python-dotenv is installed.
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # pragma: no cover - dotenv is optional at runtime.
    pass


def _get_int(name: str, default: int) -> int:
    """Read an integer environment variable, falling back to ``default``."""
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return int(raw)
    except ValueError as exc:  # pragma: no cover - defensive.
        raise ValueError(f"Environment variable {name!r} must be an integer, got {raw!r}") from exc


def _get_float(name: str, default: float) -> float:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return float(raw)
    except ValueError as exc:  # pragma: no cover - defensive.
        raise ValueError(f"Environment variable {name!r} must be a number, got {raw!r}") from exc


@dataclass(frozen=True)
class DatabaseConfig:
    """MySQL connection settings, read from the environment."""

    host: str = os.getenv("DB_HOST", "localhost")
    port: int = _get_int("DB_PORT", 3306)
    user: str = os.getenv("DB_USER", "root")
    password: str = os.getenv("DB_PASSWORD", "")
    database: str = os.getenv("DB_NAME", "EBS")


@dataclass(frozen=True)
class BillingConfig:
    """Tariff and billing rules. Tunable without touching code."""

    unit_rate: float = _get_float("EBS_UNIT_RATE", 150.0)  # currency per unit
    fine_per_day: float = _get_float("EBS_FINE_PER_DAY", 30.0)  # late fee per day
    gst_rate: float = _get_float("EBS_GST_RATE", 0.15)  # 15% GST
    due_in_days: int = _get_int("EBS_DUE_IN_DAYS", 15)  # days until a bill is due
    currency_symbol: str = os.getenv("EBS_CURRENCY", "Rs.")


DB = DatabaseConfig()
BILLING = BillingConfig()
