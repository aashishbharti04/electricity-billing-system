<div align="center">

# ⚡ Electricity Billing System

**A secure, open-source, console-based electricity billing application built with Python & MySQL.**

[![CI](https://github.com/aashishbharti04/electricity-billing-system/actions/workflows/ci.yml/badge.svg)](https://github.com/aashishbharti04/electricity-billing-system/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

</div>

---

## 📖 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Screenshots](#-screenshots)
- [Tech Stack](#-tech-stack)
- [Installation](#-installation)
- [Usage](#-usage)
- [Configuration](#-configuration)
- [Deployment](#-deployment)
- [Project Structure](#-project-structure)
- [Documentation](#-documentation)
- [Contributing](#-contributing)
- [FAQ](#-faq)
- [License](#-license)
- [Contact](#-contact)

## 🔎 Overview

Electricity Billing System (EBS) is a command-line application that lets a utility
operator register users, manage customer accounts, generate electricity bills
(with late fines and GST), view customer details, and visualise billing data.

It began life as a Class-12 school project and has been **refactored into a
production-ready, open-source package** — fixing security flaws (SQL injection,
plain-text passwords, hard-coded credentials) and reorganising a single 200-line
script into a clean, tested, documented Python package — **without losing any
features**.

## ✨ Features

- 👤 **User accounts** — register and log in with **securely hashed passwords** (PBKDF2-HMAC-SHA256).
- 🏦 **Customer management** — add new customers (with bank, contact and meter details) and delete accounts.
- 🧾 **Billing** — simulated meter readings, per-unit tariff, **late-payment fines**, and **GST** calculation.
- 📜 **Customer view** — full profile plus complete transaction history with paid/unpaid status.
- 📊 **Billing chart** — bar chart of total billed amounts per account (degrades to a text chart without matplotlib).
- 🛡️ **Security-first** — parameterised SQL, environment-based secrets, input validation.
- 🎨 **Polished CLI UX** — coloured output, banner & footer, loading spinner, and friendly empty/error states.
- 🧪 **Tested & documented** — unit tests, CI, and a full `docs/` set.

## 📸 Screenshots

| Main Menu | Billing |
| --------- | ------- |
| ![Main menu, error and exit states with footer](docs/screenshots/menu.png) | ![Itemised bill with late fine and GST](docs/screenshots/billing.png) |

**Customer details & transaction history**

![Customer details, transaction history and empty state](docs/screenshots/details.png)

> These images are rendered from **real application output**. Regenerate them with:
> `FORCE_COLOR=1 python scripts/capture_screens.py && python scripts/render_screens.py`

## 🧰 Tech Stack

- **Language:** Python 3.9+
- **Database:** MySQL 5.7+ / 8.x
- **Libraries:** `mysql-connector-python`, `python-dotenv`, `matplotlib` (optional), `colorama` (optional)
- **Tooling:** `pytest`, `ruff`, GitHub Actions

## 🚀 Installation

### Prerequisites

- Python **3.9 or newer**
- A running **MySQL** server

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/aashishbharti04/electricity-billing-system.git
cd electricity-billing-system

# 2. Create and activate a virtual environment
python -m venv .venv
# Windows:        .venv\Scripts\activate
# macOS / Linux:  source .venv/bin/activate

# 3. Install the package (with optional extras)
pip install -e ".[charts,color]"

# 4. Configure your environment
cp .env.example .env        # then edit .env with your MySQL credentials
```

The database and tables are created **automatically** on first run — you do not
need to run any SQL by hand.

## ▶️ Usage

Run the application using either of these:

```bash
ebs                 # console script installed by pip
# or
python -m ebs       # run the package directly
```

Then follow the on-screen menu:

```
1. New User          → register an account
2. Existing User     → log in, then:
     1. Account Settings → add / delete a customer
     2. New Transaction  → generate and pay a bill
     3. View Details     → profile + transaction history
     4. Billing Chart    → visualise totals per account
     5. Log out
3. Exit
```

## ⚙️ Configuration

All configuration is read from environment variables (loaded from `.env`).
See [`.env.example`](.env.example) for the full list.

| Variable           | Description                          | Default     |
| ------------------ | ------------------------------------ | ----------- |
| `DB_HOST`          | MySQL host                           | `localhost` |
| `DB_PORT`          | MySQL port                           | `3306`      |
| `DB_USER`          | MySQL user                           | `root`      |
| `DB_PASSWORD`      | MySQL password                       | _(empty)_   |
| `DB_NAME`          | Database name                        | `EBS`       |
| `EBS_UNIT_RATE`    | Price per unit                       | `150`       |
| `EBS_FINE_PER_DAY` | Late fee per day                     | `30`        |
| `EBS_GST_RATE`     | GST rate (`0.15` = 15%)              | `0.15`      |
| `EBS_DUE_IN_DAYS`  | Days until a bill is due             | `15`        |
| `EBS_CURRENCY`     | Currency symbol shown in the UI      | `Rs.`       |

## 🌐 Deployment

This is a self-contained CLI application. To run it on a server:

```bash
git clone https://github.com/aashishbharti04/electricity-billing-system.git
cd electricity-billing-system
python -m venv .venv && source .venv/bin/activate
pip install ".[charts,color]"
cp .env.example .env   # configure a least-privilege MySQL user
ebs
```

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for production hardening, MySQL setup,
and running inside Docker or `tmux`.

## 🗂️ Project Structure

```
src/ebs/        # application package (config, database, auth, billing, ...)
tests/          # unit tests
docs/           # architecture, database, deployment, development guides
.github/        # issue/PR templates and CI workflows
```

See [docs/FOLDER_STRUCTURE.md](docs/FOLDER_STRUCTURE.md) for a full breakdown.

## 📚 Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Folder Structure](docs/FOLDER_STRUCTURE.md)
- [Database & API Reference](docs/DATABASE.md)
- [Deployment Guide](docs/DEPLOYMENT.md)
- [Development Setup](docs/DEVELOPMENT.md)

## 🤝 Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) and our
[Code of Conduct](CODE_OF_CONDUCT.md) to get started. Good first issues are
labelled `good first issue`.

## ❓ FAQ

<details>
<summary><b>Do I need to create the database manually?</b></summary>
No. On first run the app creates the database and all tables if they don't exist.
</details>

<details>
<summary><b>I get a connection error on startup.</b></summary>
Make sure MySQL is running and your <code>.env</code> values (host, port, user,
password) are correct. The error message tells you which host/user was tried.
</details>

<details>
<summary><b>The billing chart doesn't open.</b></summary>
Install the optional charts extra: <code>pip install ".[charts]"</code>. Without
matplotlib, a text-based chart is shown instead.
</details>

<details>
<summary><b>Output has no colours on Windows.</b></summary>
Install the colour extra: <code>pip install ".[color]"</code>, or set
<code>NO_COLOR=1</code> to disable colours entirely.
</details>

<details>
<summary><b>Where did the original <code>EBS-2.py</code> / <code>ebs-5.py</code> go?</b></summary>
Their functionality now lives in the <code>ebs</code> package. The originals are
preserved in git history at the baseline commit.
</details>

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE)
file for details.

---

<div align="center">

### 📬 Contact

**Aashish Bharti** · [aashish@marketdoctorsonline.com](mailto:aashish@marketdoctorsonline.com)

[![LinkedIn](https://img.shields.io/badge/LinkedIn-0A66C2?logo=linkedin&logoColor=white)](https://in.linkedin.com/in/aashana1012)
[![GitHub](https://img.shields.io/badge/GitHub-181717?logo=github&logoColor=white)](https://github.com/aashishbharti04)
[![YouTube](https://img.shields.io/badge/YouTube-FF0000?logo=youtube&logoColor=white)](https://www.youtube.com/@CodeWithAsur)
[![Instagram](https://img.shields.io/badge/Instagram-E4405F?logo=instagram&logoColor=white)](https://www.instagram.com/asurwave1012)

© Electricity Billing System. All rights reserved.

_This project is open source and available for educational, learning, and community contributions._

</div>
