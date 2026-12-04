# PLAN.md - FRIDAY Project

## Week 18: BARBIE in a box

### Box 1: FRIDAY (The App)
- **What it gets:** Python 3.12 environment, files (friday/ directory), network access (to talk to APIs), and `FRIDAY_API_KEY` from the environment at runtime.
- **What it must NEVER get:** The `.env` file, the `.git` folder, or any hardcoded secrets in the image.
- **Dependencies:** Python 3.12 (`python:3.12-slim`), packages from `requirements.txt` (installed via pip).
- **Done when:** `docker compose up` starts the app and `docker history` shows no API keys.

### Box 2: Database
- **What it gets:** A named volume (`friday-data`) mounted at `/data`.
- **What it must NEVER get:** Public port exposure (it only talks to FRIDAY).
- **Dependencies:** SQLite file at `/data/friday.db` (configured via `FRIDAY_DB` environment variable).
- **Done when:** Data written to `/data/friday.db` survives a `docker compose down` and `up`.

### Box 3: Sandbox (Code Execution)
- **What it gets:** Fresh `python:3.12-slim` image, code via stdin, 256MB RAM, 10s max timeout.
- **What it must NEVER get:** Network access, host environment variables, write access to the host, or root privileges.
- **Dependencies:** Docker engine available on the host.
- **Done when:** Escape tests pass (network blocked, env empty, timeout enforced, memory limited, no file writes persisted).