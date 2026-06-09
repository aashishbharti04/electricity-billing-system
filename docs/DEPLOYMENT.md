# Deployment Guide

The Electricity Billing System is a self-contained CLI application. This guide
covers running it reliably on a server.

## 1. Provision MySQL

Create a dedicated, **least-privilege** database user (do not use `root` in
production):

```sql
CREATE DATABASE IF NOT EXISTS EBS CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'ebs_app'@'%' IDENTIFIED BY 'a-strong-password';
GRANT SELECT, INSERT, UPDATE, DELETE ON EBS.* TO 'ebs_app'@'%';
-- The app can create its own tables; grant CREATE too if you want auto-schema:
GRANT CREATE ON EBS.* TO 'ebs_app'@'%';
FLUSH PRIVILEGES;
```

## 2. Install the application

```bash
git clone https://github.com/aashishbharti04/electricity-billing-system.git
cd electricity-billing-system
python -m venv .venv && source .venv/bin/activate
pip install ".[charts,color]"
```

## 3. Configure the environment

```bash
cp .env.example .env
```

Edit `.env`:

```env
DB_HOST=your-db-host
DB_PORT=3306
DB_USER=ebs_app
DB_PASSWORD=a-strong-password
DB_NAME=EBS
```

Keep `.env` readable only by the service account:

```bash
chmod 600 .env
```

## 4. Run

```bash
ebs
```

The schema is created automatically on first run.

## Running in the background

For an interactive CLI on a remote host, use a terminal multiplexer:

```bash
tmux new -s ebs
ebs
# detach with Ctrl-b then d; reattach with: tmux attach -t ebs
```

## Docker (optional)

A minimal `Dockerfile`:

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir ".[charts,color]"
ENTRYPOINT ["ebs"]
```

Run it (passing configuration via environment variables):

```bash
docker build -t ebs .
docker run -it --rm \
  -e DB_HOST=host.docker.internal \
  -e DB_USER=ebs_app \
  -e DB_PASSWORD=a-strong-password \
  -e DB_NAME=EBS \
  ebs
```

> The chart feature (`matplotlib`) needs a display; in headless containers the app
> automatically falls back to a text-based chart.

## Hardening checklist

- [ ] Dedicated, least-privilege MySQL user (not `root`)
- [ ] `.env` not committed and permissioned `600`
- [ ] Database reachable only from trusted hosts / network
- [ ] Dependencies kept current (`pip list --outdated`)
- [ ] Regular database backups
