# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-06-09

The first production-ready, open-source release. The original Class-12 project
was refactored from a single monolithic script into a clean, secure Python package
while **preserving every feature** (registration, login, customer management,
billing with late fines and GST, detail views, and the billing chart).

### Added
- Modular package layout under `src/ebs/` (`config`, `database`, `security`,
  `auth`, `customers`, `billing`, `validators`, `reports`, `ui`, `cli`).
- Salted **PBKDF2-HMAC-SHA256 password hashing** (`security.py`).
- Environment-based configuration via `.env` (`config.py`, `.env.example`).
- Input validation for email, phone and PIN code (`validators.py`).
- Coloured terminal UI with banner, **footer (contact + social links)**,
  loading spinner, and empty/error states (`ui.py`).
- Graceful billing chart that degrades to a text summary without matplotlib.
- Unit tests for billing, security and validators (`tests/`).
- Full documentation set (`docs/`), open-source community files, GitHub issue/PR
  templates, and a CI workflow (lint, build, tests).
- Packaging via `pyproject.toml`, exposing an `ebs` console command.
- `FORCE_COLOR` support in the UI (alongside `NO_COLOR`).
- Documentation screenshots generated from real application output, plus the
  capture/render tooling under `scripts/` (`docs/screenshots/`).

### Changed
- All database access now uses **parameterised queries** (was string formatting).
- Schema rebuilt with `users` / `customers` / `transactions`, proper types,
  foreign keys with `ON DELETE CASCADE`, and `CREATE TABLE IF NOT EXISTS`.
- Menu loops rewritten with correct control flow.

### Fixed
- **SQL injection** vulnerabilities throughout the original script.
- Plain-text password storage.
- Hard-coded database credentials.
- `while c == 'YES' or "yes"` always-true loop condition.
- Account deletion path that double-executed cursors and crashed.
- `timedelta`-times-int bug and inconsistent GST application in billing.

### Removed
- Legacy monolithic scripts `EBS-2.py` and `ebs-5.py` (their behaviour now lives
  in the `ebs` package; the originals remain in git history at the baseline commit).

[1.0.0]: https://github.com/aashishbharti04/electricity-billing-system/releases/tag/v1.0.0
