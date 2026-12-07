# FRIDAY in a box

FRIDAY runs from Docker Compose with a persistent SQLite volume. Its generated-code tool runs each program in a fresh, resource-limited container with no network, no host mounts, no inherited API settings, and a read-only filesystem except for temporary scratch space.

## Start

Install Docker Desktop or Docker Engine, then run:

```powershell
docker compose up --build
```

To pass a real model key while running locally, put `FRIDAY_API_KEY=...` in an untracked `.env` file beside `compose.yaml`. Never put a real key in Git or a Dockerfile. The sandbox never receives that setting.

Stop with `docker compose down`. The `friday-data` named volume preserves SQLite memory. Use `docker compose down -v` only when you intend to delete that data.

## Verify

```powershell
python -m pytest tests/test_box_files.py tests/test_sandbox.py
docker pull python:3.12-slim
python -m pytest tests/test_escape.py
python scripts/check_history.py
```

The escape tests require a running Docker daemon. GitHub Actions runs the unit and history checks on pushes and pull requests; the `boxes` workflow runs the container escape tests there.

See [PLAN.md](./PLAN.md), [diagram-w18.svg](./diagram-w18.svg), and [NOTES-w18.md](./NOTES-w18.md) for the architecture, boundaries, and build notes. The prior-week FRIDAY attack suite is not present in this starter; copy it into `tests/` and `friday/` before claiming that it is covered by CI.
