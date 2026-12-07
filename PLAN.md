# FRIDAY in a box

## Week 18: what runs where

### Box 1: FRIDAY

- **Gets:** The application code, Python 3.12, installed packages, and runtime settings passed by Compose. It can reach external model APIs when run outside the isolated code sandbox.
- **Never gets:** A key baked into an image layer, the host `.env` file, Git history, or access to the code sandbox's Docker controls.
- **Home:** `/app`; the database volume is mounted separately at `/data`.

### Box 2: SQLite memory

- **Gets:** A named Docker volume mounted at `/data`; SQLite stores its database at `/data/friday.db`.
- **Never gets:** A published database port or a mount of the host's project files.
- **Lifetime:** The data survives `docker compose down`; `docker compose down -v` deliberately deletes it.

### Box 3: generated-code sandbox

- **Gets:** One Python program over stdin in a fresh `python:3.12-slim` container, 256 MiB memory, one CPU, at most 64 processes, a 10-second cap, and a temporary `/tmp`.
- **Never gets:** Network access, FRIDAY's environment variables, host mounts, writable root files, root privileges, Linux capabilities, or new privileges.
- **Lifetime:** Each run is removed on exit. If the time limit expires, the container is killed.

## Five doors and proof

The drawing in [diagram-w18.svg](./diagram-w18.svg) shows the boundaries and the five escape doors: network, secrets, time, memory, and files. `tests/test_escape.py` attempts each boundary using a real container; `tests/test_sandbox.py` checks the command and its limits without Docker. The `boxes` workflow runs the escape and project tests on pushes and pull requests. The `tests` workflow also scans reachable Git history for common real credential formats. The previous week's assistant and attack-suite source is not in this starter, so those files must be added before claiming those behaviors are covered.

The image build installs from `requirements.txt` before copying application code. `.dockerignore` keeps local credentials, Git history, and test/build clutter out of the build context. `FRIDAY_API_KEY` is injected at runtime by Compose and is not part of the image.