# Development Setup

## Prerequisites

- Python **3.9+**
- A running **MySQL** server (local or remote)
- `git`

## Setup

```bash
# Clone
git clone https://github.com/aashishbharti04/electricity-billing-system.git
cd electricity-billing-system

# Virtual environment
python -m venv .venv
# Windows:        .venv\Scripts\activate
# macOS / Linux:  source .venv/bin/activate

# Install with all extras and dev tooling
pip install -e ".[dev,charts,color]"

# Environment
cp .env.example .env     # edit DB_* values to match your MySQL
```

## Running

```bash
ebs            # via the installed console script
python -m ebs  # or run the package directly
```

## Quality checks

```bash
ruff check .            # lint
ruff format .           # auto-format
ruff format --check .   # verify formatting (what CI runs)
pytest                  # run tests
pytest --cov=ebs        # with coverage
```

`pyproject.toml` sets `pythonpath = ["src"]` for pytest, so tests find the package
without installing it. Lint/format rules also live in `pyproject.toml`.

## Project conventions

- **Conventional Commits** for messages (`feat:`, `fix:`, `docs:`, `chore:`, …).
- Keep business logic pure and I/O at the edges so it stays testable.
- Use parameterised SQL (`%s`) exclusively — never string-format queries.
- Add tests alongside behavioural changes.

## Working without MySQL

The pure-logic modules (`billing`, `security`, `validators`) need no database, so
their tests run anywhere. Only flows that touch `database.py` require a live MySQL
instance.

## Troubleshooting

| Symptom                            | Fix                                                        |
| ---------------------------------- | ---------------------------------------------------------- |
| `DatabaseError` on startup         | Check MySQL is up and `.env` credentials are correct.      |
| No colours in the terminal         | `pip install ".[color]"`, or unset `NO_COLOR`.             |
| Chart window doesn't open          | `pip install ".[charts]"` (matplotlib).                    |
| `ModuleNotFoundError: ebs`         | Run `pip install -e .` or use `PYTHONPATH=src`.            |
