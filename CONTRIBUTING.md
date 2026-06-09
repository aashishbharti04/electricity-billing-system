# Contributing to Electricity Billing System

First off, thank you for taking the time to contribute! 🎉 This project is open
source and welcomes contributions from learners and developers of all levels.

## Code of Conduct

This project and everyone participating in it is governed by our
[Code of Conduct](CODE_OF_CONDUCT.md). By participating, you are expected to
uphold it. Please report unacceptable behaviour to
[aashish@marketdoctorsonline.com](mailto:aashish@marketdoctorsonline.com).

## Ways to Contribute

- 🐛 **Report bugs** using the bug report template.
- ✨ **Suggest features** using the feature request template.
- 📖 **Improve documentation** — fix typos, clarify steps, add examples.
- 🧑‍💻 **Submit code** — fix a bug or implement a feature.

## Development Setup

```bash
# 1. Fork and clone the repository
git clone https://github.com/<your-username>/electricity-billing-system.git
cd electricity-billing-system

# 2. Create and activate a virtual environment
python -m venv .venv
# Windows:  .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate

# 3. Install in editable mode with dev tools
pip install -e ".[dev,charts,color]"

# 4. Copy the environment template and fill in your MySQL details
cp .env.example .env
```

See [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) for full details.

## Making Changes

1. Create a branch: `git checkout -b feature/short-description`.
2. Make your change. Keep it focused — one logical change per pull request.
3. Add or update tests in `tests/` where it makes sense.
4. Run the checks below and make sure they pass.
5. Commit using clear messages (we follow
   [Conventional Commits](https://www.conventionalcommits.org/), e.g.
   `fix: handle empty transaction list`).
6. Push and open a pull request using the PR template.

## Quality Checks

Run these before opening a pull request — CI runs the same:

```bash
ruff check .          # lint
ruff format --check . # formatting
pytest                # tests
```

## Coding Guidelines

- Target Python 3.9+ and keep the standard-library-first philosophy.
- **Never** build SQL with string formatting — always use parameterised queries.
- Keep business logic free of I/O so it stays unit-testable (see `billing.py`).
- Add docstrings to public functions and comment only where intent is non-obvious.

## Pull Request Review

A maintainer will review your PR. Please be patient and responsive to feedback.
Once approved and CI is green, it will be merged. Thank you! 🙌
