# FRIDAY in a box: the week 18 starter

Copy these files into your week 18 repo, next to your FRIDAY code, its `requirements.txt` and `.github/workflows/tests.yml`:

- `Dockerfile`, `.dockerignore`, `compose.yaml`: FRIDAY's box and its database's home (deck 2).
- `friday/sandbox.py`: the code tool, `run_code(code, timeout=5)`, a fresh box with no doors (deck 3).
- `tests/test_sandbox.py`, `tests/test_box_files.py`: red until the TODOs are done. They need no Docker.
- `tests/test_escape.py`: one escape test per door, run against the real box. Skipped where Docker isn't running.
- `.github/workflows/boxes.yml`: builds the box and runs every test on each push and pull request (deck 4).

First install Docker with the Docker setup guide (`/tools/docker-setup.html` on Converge).

Also copy in last week's attack suite from your week 17 repo: `friday/duel.py`, `friday/shield.py`,
`friday/fooled_model.py`, `tests/attacks.py`, `tests/test_attacks.py` and `tests/test_shield.py`. `boxes.yml` runs
`python -m pytest tests/`, so the attack suite runs beside the escape tests on every push.

## Fill in the TODOs

Each TODO names the card that teaches it. Run the tests after each one:

```
python -m pytest tests/test_box_files.py tests/test_sandbox.py
```

1 and 2: the `Dockerfile` order. 3: `.dockerignore`. 4: `compose.yaml`. 5 to 8: `friday/sandbox.py`. 9: the three
escape tests left to write in `tests/test_escape.py`.

Your FRIDAY reads its database path from a setting, so the same code works on your laptop and in the box:

```python
DB_PATH = os.environ.get("FRIDAY_DB", "friday.db")
```

## Run it

```
docker build -t friday .
docker history --no-trunc friday       # no key in any step
docker compose up                      # FRIDAY and its database
docker pull python:3.12-slim           # once, before the escape tests
python -m pytest tests/
```

Then open the pull request that removes `--network none` from `FLAGS`, let the boxes workflow block it, and put its
number in `converge.json` as `{"blocked_pr": 7}`.
