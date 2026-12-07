"""Checks on FRIDAY's box files (week 18, deck 2): the Dockerfile, .dockerignore and compose.yaml.

    python -m pytest tests/test_box_files.py
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent


def steps(text):
    """The Dockerfile's instructions, in order, without comments: [("COPY", "requirements.txt ."), ...]."""
    out = []
    for line in text.splitlines():
        m = re.match(r"^\s*([A-Za-z]+)\s+(.*)$", line)
        if m and not line.lstrip().startswith("#"):
            out.append((m.group(1).upper(), m.group(2).strip()))
    return out


def test_packages_go_in_before_the_code():
    s = steps((ROOT / "Dockerfile").read_text())
    kinds = [k + " " + a for k, a in s]
    req = next((i for i, k in enumerate(kinds) if k.startswith("COPY requirements")), None)
    pip = next((i for i, k in enumerate(kinds) if k.startswith("RUN") and "pip install" in k and "requirements" in k), None)
    code = next((i for i, k in enumerate(kinds) if k.startswith("COPY") and "requirements" not in k), None)
    assert req is not None and pip is not None, f"Copy requirements.txt and install packages. Got {kinds}."
    assert code is not None, f"Copy application code into the image. Got {kinds}."
    assert req < pip < code, f"Install dependencies before copying application code. Got {kinds}."
    assert not any(k == "ENV" and re.search(r"KEY|TOKEN|SECRET", a, re.I) for k, a in s), "No key in an ENV line: it would be baked into the image (deck 2, \"key-in-image\")."


def test_the_key_and_the_history_stay_out_of_the_build():
    lines = {line.strip().rstrip("/") for line in (ROOT / ".dockerignore").read_text().splitlines() if line.strip() and not line.startswith("#")}
    missing = [x for x in (".env", ".git") if x not in lines]
    assert not missing, f"Exclude {' and '.join(missing)} from the Docker build context."


def test_compose_starts_friday_with_a_home_for_its_data():
    text = (ROOT / "compose.yaml").read_text()
    live = "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("#"))
    assert re.search(r"^    build:\s*\.\s*$", live, re.M), "Compose must build the friday service from this directory."
    assert re.search(r"^      FRIDAY_API_KEY:\s*\$\{FRIDAY_API_KEY\}\s*$", live, re.M), "Compose must pass FRIDAY_API_KEY only at runtime."
    has_db = re.search(r"^  db:\s*$", live, re.M)
    has_volume = re.search(r"^      - friday-data:/data\s*$", live, re.M) and re.search(r"^volumes:\s*\n  friday-data:", live, re.M)
    assert has_db or has_volume, "Compose must provide a database service or named data volume."


def test_ci_runs_tests_on_pushes_and_scans_git_history():
    workflows = ROOT / ".github" / "workflows"
    boxes = (workflows / "boxes.yml").read_text()
    tests = (workflows / "tests.yml").read_text()
    history_scan = (ROOT / "scripts" / "check_history.py").read_text()

    assert "on: [push, pull_request]" in boxes
    assert "python -m pytest tests/" in boxes
    assert "on: [push, pull_request]" in tests
    assert "python scripts/check_history.py" in tests
    assert '"git", "rev-list", "--all"' in history_scan
    assert "continue-on-error" not in boxes + tests
    assert "|| true" not in boxes + tests


def test_friday_initializes_its_database_at_the_configured_path(tmp_path, monkeypatch):
    import sqlite3

    from friday.__main__ import initialize_database

    db_path = tmp_path / "memory.db"
    monkeypatch.setenv("FRIDAY_DB", str(db_path))
    initialize_database(str(db_path))

    with sqlite3.connect(db_path) as database:
        tables = {row[0] for row in database.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )}
    assert "memories" in tables
