# Architecture

This document describes how the Electricity Billing System is structured and why.

## Goals

- **Separation of concerns** — UI, business logic, and data access are independent.
- **Testability** — pure logic (billing maths, hashing, validation) has no I/O so it
  can be unit-tested without a database.
- **Security** — no hard-coded secrets, parameterised SQL, hashed passwords.

## Layers

```
┌───────────────────────────────────────────────┐
│  Presentation (CLI)                            │
│  cli.py  ·  ui.py                              │  menus, prompts, colours, states
├───────────────────────────────────────────────┤
│  Domain / business logic                       │
│  billing.py · auth.py · customers.py           │  rules, calculations
│  validators.py · security.py                   │  validation, hashing (pure)
├───────────────────────────────────────────────┤
│  Data access                                   │
│  database.py                                   │  connection, schema, queries
├───────────────────────────────────────────────┤
│  Configuration                                 │
│  config.py  ·  .env                            │  environment-driven settings
└───────────────────────────────────────────────┘
                     │
                     ▼
              MySQL database
```

## Module responsibilities

| Module          | Responsibility |
| --------------- | -------------- |
| `config.py`     | Reads settings from environment variables into frozen dataclasses. |
| `database.py`   | Connection management (context manager), schema creation, `DatabaseError`. |
| `security.py`   | PBKDF2 password hashing and constant-time verification (pure). |
| `validators.py` | Email / phone / PIN / non-empty validation (pure). |
| `auth.py`       | User registration and authentication. |
| `customers.py`  | Customer CRUD and billing data queries. |
| `billing.py`    | `compute_bill` (pure tariff maths) + transaction persistence. |
| `reports.py`    | Customer detail view and the billing chart. |
| `ui.py`         | Terminal UX: banner, footer, colours, spinner, empty/error states, prompts. |
| `cli.py`        | Orchestrates menus and user flows; the application entry point (`run`). |

## Key design decisions

- **Pure functions for logic.** `compute_bill`, `hash_password`, and the validators
  take inputs and return outputs with no side effects, making them trivial to test.
- **Context-managed connections.** `get_connection()` guarantees connections are
  closed, avoiding leaks.
- **Parameterised queries only.** Every query uses `%s` placeholders; user input is
  never interpolated into SQL.
- **Graceful degradation.** The chart falls back to text without matplotlib; colours
  disable automatically when output is not a TTY or `NO_COLOR` is set.

## Request flow example — "New Transaction"

1. `cli._transaction_flow()` asks for an account number.
2. `billing.meter_reading()` simulates units consumed.
3. `billing.compute_bill()` computes base amount, fine, GST and total (pure).
4. `ui` renders the itemised bill with colours and states.
5. `billing.record_transaction()` persists the result via a parameterised insert.
