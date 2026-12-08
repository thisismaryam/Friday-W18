# FRIDAY in a box

FRIDAY runs via Docker Compose using a persistent SQLite volume. When FRIDAY's generated-code tool runs a program, it uses a fresh, resource-limited container with:

* No network access
* No host mounts
* No inherited API settings
* A read-only filesystem (except for temporary scratch space)

## Start

First, install Docker Desktop or Docker Engine, and run:

```powershell
docker compose up --build

```

To use a real model key locally, add `FRIDAY_API_KEY=...` to an untracked `.env` file next to `compose.yaml`. Never commit a real key to Git or put it in a Dockerfile. This setting is never passed to the sandbox.

To stop FRIDAY, run `docker compose down`. Your SQLite memory stays saved in the `friday-data` named volume. Only run `docker compose down -v` if you want to delete that data.

## Verify

Run the setup, sandbox, escape, and history checks:

```powershell
python -m pytest tests/test_box_files.py tests/test_sandbox.py
docker pull python:3.12-slim
python -m pytest tests/test_escape.py
python scripts/check_history.py

```

The escape tests need a running Docker daemon. On pushes and pull requests, GitHub Actions runs the unit and history checks, while the `boxes` workflow runs the container escape tests.

For architecture details, boundaries, and build notes, check [PLAN.md](https://www.google.com/search?q=./PLAN.md), [diagram-w18.svg](https://www.google.com/search?q=./diagram-w18.svg), and [NOTES-w18.md](https://www.google.com/search?q=./NOTES-w18.md). Note that this starter does not include the prior-week FRIDAY attack suite—copy it into `tests/` and `friday/` before saying it is covered by CI.