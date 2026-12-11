```markdown
# FRIDAY in a box

FRIDAY operates through Docker Compose and persists state in a SQLite volume. Each time FRIDAY executes generated code, it launches a clean, tightly bounded container featuring:

- No external network connectivity
- Zero host volume mounts
- No passed-through API credentials
- A read-only root filesystem (with limited temporary scratch space)

## Start

Begin by setting up Docker Desktop or Docker Engine, then run:

```powershell
docker compose up --build

```

To configure a model key for local use, put `FRIDAY_API_KEY=...` inside an untracked `.env` file beside `compose.yaml`. Do not commit live secrets to Git or bake them into a Dockerfile. That key is never exposed inside the sandbox.

Stop FRIDAY with `docker compose down` while preserving your SQLite history in the `friday-data` named volume. Pass `-v` (`docker compose down -v`) only when you want to remove that stored data.

## Verify

Run the setup, sandbox, escape, and history test suites:

```powershell
python -m pytest tests/test_box_files.py tests/test_sandbox.py
docker pull python:3.12-slim
python -m pytest tests/test_escape.py
python scripts/check_history.py

```

Running the escape suite requires a live Docker daemon. GitHub Actions executes the unit and history checks on pushes and pull requests, whereas the `boxes` workflow handles container escape testing.

Review [PLAN.md](https://www.google.com/search?q=./PLAN.md), [diagram-w18.svg](https://www.google.com/search?q=./diagram-w18.md), and [NOTES-w18.md](https://www.google.com/search?q=./NOTES-w18.md) for system architecture, isolation boundaries, and implementation notes. Note that the prior-week FRIDAY attack suite is not included in this starter—add it under `tests/` and `friday/` before stating that CI covers it.

```

```
