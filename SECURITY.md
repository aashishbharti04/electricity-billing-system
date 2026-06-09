# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |

## Reporting a Vulnerability

We take security seriously. If you discover a security vulnerability, please
**do not open a public issue**. Instead, email
[aashish@marketdoctorsonline.com](mailto:aashish@marketdoctorsonline.com) with:

- A description of the vulnerability and its potential impact
- Steps to reproduce it
- Any suggested remediation, if known

You can expect an acknowledgement within **72 hours** and a fix or mitigation
plan once the report has been validated. Please give us a reasonable amount of
time to address the issue before any public disclosure.

## Security Practices in This Project

This project follows several security best practices:

- **No hard-coded secrets** — all credentials are read from environment
  variables (`.env`), which is git-ignored. See `.env.example`.
- **Parameterised SQL queries everywhere** — protecting against SQL injection.
- **Salted password hashing** — passwords are stored using PBKDF2-HMAC-SHA256
  with a per-user salt and 200,000 iterations (`src/ebs/security.py`).
- **Constant-time password comparison** — mitigating timing side-channels.
- **Input validation** — user input is validated before use (`validators.py`).

## Hardening Recommendations for Deployments

- Use a dedicated MySQL user with the **least privileges** required, not `root`.
- Restrict database network access to trusted hosts only.
- Keep dependencies up to date (`pip list --outdated`).
- Never commit your real `.env` file.
