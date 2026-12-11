# FRIDAY in a box

FRIDAY runs with Docker Compose and stores data in a persistent SQLite volume. Whenever FRIDAY's code-execution tool runs a script, it spins up a new, resource-constrained container with:

- Zero network access
- No mounted host directories
- No inherited API configuration
- A read-only filesystem (aside from a temporary scratch area)

## Start

Start by installing Docker Desktop or Docker Engine, then run:

```powershell
docker compose up --build


For a local model key, set `FRIDAY_API_KEY=...` in an untracked `.env` file placed alongside `compose.yaml`. Keep real keys out of Git and Dockerfiles. This variable is never forwarded into the sandbox.

Run `docker compose down` to stop FRIDAY while keeping your SQLite memory intact in the `friday-data` named volume. Use `docker compose down -v` only if you want to wipe that volume.

## Verify

Execute the setup, sandbox, escape, and history checks:

```powershell
python -m pytest tests/test_box_files.py tests/test_sandbox.py
docker pull python:3.12-slim
python -m pytest tests/test_escape.py
python scripts/check_history.py

```

The escape tests require an active Docker daemon. On pushes and pull requests, GitHub Actions runs the unit and history checks, while the `boxes` workflow runs the container escape tests.

See [PLAN.md](https://www.google.com/search?q=./PLAN.md), [diagram-w18.svg](https://www.google.com/search?q=./diagram-w18.svg), and [NOTES-w18.md](https://www.google.com/search?q=./NOTES-w18.md) for architecture details, boundaries, and build notes. Keep in mind that this starter omits the prior-week FRIDAY attack suite—copy it into `tests/` and `friday/` before claiming CI coverage.

```

```
