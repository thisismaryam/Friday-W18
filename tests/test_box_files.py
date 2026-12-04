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
    assert req is not None and pip is not None, f"TODO 1 in the Dockerfile: COPY requirements.txt . then RUN pip install -r requirements.txt. Got {kinds}."
    assert code is not None, f"TODO 2 in the Dockerfile: copy the rest of the code, for example COPY . . Got {kinds}."
    assert req < pip < code, f"TODO 1 and 2: the package list, then the install, then the code. Got {kinds}."
    assert not any(k == "ENV" and re.search(r"KEY|TOKEN|SECRET", a, re.I) for k, a in s), "No key in an ENV line: it would be baked into the image (deck 2, \"key-in-image\")."


def test_the_key_and_the_history_stay_out_of_the_build():
    lines = {line.strip().rstrip("/") for line in (ROOT / ".dockerignore").read_text().splitlines() if line.strip() and not line.startswith("#")}
    missing = [x for x in (".env", ".git") if x not in lines]
    assert not missing, f"TODO 3 in .dockerignore: add {' and '.join(missing)}, one per line, so COPY . . can't pack them."


def test_compose_starts_friday_with_a_home_for_its_data():
    text = (ROOT / "compose.yaml").read_text()
    live = "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("#"))
    assert re.search(r"^    build:\s*\.\s*$", live, re.M), "TODO 4a in compose.yaml: build: . under the friday service."
    assert re.search(r"^      FRIDAY_API_KEY:\s*\$\{FRIDAY_API_KEY\}\s*$", live, re.M), "TODO 4b in compose.yaml: FRIDAY_API_KEY: ${FRIDAY_API_KEY} under environment."
    has_db = re.search(r"^  db:\s*$", live, re.M)
    has_volume = re.search(r"^      - friday-data:/data\s*$", live, re.M) and re.search(r"^volumes:\s*\n  friday-data:", live, re.M)
    assert has_db or has_volume, "TODO 4c in compose.yaml: under friday, volumes: with - friday-data:/data (or a db service)."
