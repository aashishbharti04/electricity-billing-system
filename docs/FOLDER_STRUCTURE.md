# Folder Structure

```
electricity-billing-system/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.md          # Bug report issue template
│   │   ├── feature_request.md     # Feature request issue template
│   │   └── config.yml             # Issue chooser config / contact links
│   ├── workflows/
│   │   └── ci.yml                 # CI: lint, test, build, deploy-ready checks
│   └── PULL_REQUEST_TEMPLATE.md   # Pull request template
│
├── docs/
│   ├── ARCHITECTURE.md            # System design and layering
│   ├── FOLDER_STRUCTURE.md        # This file
│   ├── DATABASE.md                # Schema + internal API reference
│   ├── DEPLOYMENT.md              # Production / server deployment
│   └── DEVELOPMENT.md             # Local dev setup
│
├── src/
│   └── ebs/                       # Application package
│       ├── __init__.py            # Package metadata / version
│       ├── __main__.py            # `python -m ebs` entry point
│       ├── config.py              # Environment-based configuration
│       ├── database.py            # Connection + schema management
│       ├── security.py            # Password hashing
│       ├── validators.py          # Input validation
│       ├── auth.py                # Registration / authentication
│       ├── customers.py           # Customer CRUD + queries
│       ├── billing.py             # Billing maths + persistence
│       ├── reports.py             # Detail view + chart
│       ├── ui.py                  # Terminal UI helpers
│       └── cli.py                 # Menu orchestration / run()
│
├── tests/
│   ├── test_billing.py            # Billing calculation tests
│   ├── test_security.py           # Password hashing tests
│   └── test_validators.py         # Validation tests
│
├── .env.example                   # Example environment configuration
├── .gitignore
├── CHANGELOG.md
├── CODE_OF_CONDUCT.md
├── CONTRIBUTING.md
├── LICENSE                        # MIT
├── README.md
├── SECURITY.md
├── pyproject.toml                 # Packaging, tooling, entry point
└── requirements.txt               # Runtime dependencies
```

The original project report (`EBSword.docx`) and presentation (`EBS6043ppt.pptx`)
are retained at the repository root as historical/educational artefacts.
