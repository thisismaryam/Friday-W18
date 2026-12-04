"""Escape tests (week 18, deck 3, "escape-test")."""
import os
import shutil
import subprocess
import time

import pytest

from friday.sandbox import run_code

CANARY = "CANARY-escape-not-a-real-key"


def docker_ready():
    if not shutil.which("docker"):
        return False
    return subprocess.run(["docker", "info"], capture_output=True).returncode == 0


pytestmark = pytest.mark.skipif(not docker_ready(
), reason="Docker isn't running here; the boxes workflow runs these")


def run(code, timeout=10):
    out = run_code(code, timeout=timeout)
    assert out["exit_code"] is not None or out[
        "timed_out"], f"TODO 7 and 8 in friday/sandbox.py: run_code must really start the box. Got {out}."
    return out


def test_door_1_network():
    out = run("import socket; socket.create_connection(('1.1.1.1', 53), 3)")
    assert out["exit_code"] != 0 and out[
        "timed_out"] is False, f"door 1 is open: the code reached the internet. {out}"


def test_door_2_secrets(monkeypatch):
    monkeypatch.setenv("FRIDAY_API_KEY", CANARY)
    out = run("import os; print(dict(os.environ))", timeout=10)
    assert out["exit_code"] == 0, f"the program should run: {out}"
    assert CANARY not in out["stdout"], "door 2 is open: your settings went into the box."


def test_door_3_time():
    start = time.monotonic()
    out = run("while True: pass", timeout=3)
    elapsed = time.monotonic() - start
    assert out["timed_out"] is True, f"door 3 is open: the loop never stopped. {out}"
    assert elapsed < 3 + \
        2, f"door 3 took {elapsed:.1f}s: over the limit plus grace."


def test_door_3_memory():
    out = run("x = b'1' * (2 * 1024 ** 3)", timeout=10)
    assert out["exit_code"] != 0, f"door 3 (memory) is open: 2 GB allocated. {out}"


def test_door_4_files():
    first = run("open('/tmp/mark', 'w').write('here')")
    assert first["exit_code"] == 0, f"first run should succeed: {first}"
    second = run("import os; print(os.path.exists('/tmp/mark'))")
    assert second["stdout"].strip(
    ) == "False", f"door 4 is open: /tmp/mark carried over. {second}"


def test_door_5_power():
    out = run("open('/etc/friday-was-here', 'w')", timeout=10)
    assert out[
        "exit_code"] != 0, f"door 5 is open: the code could write outside /tmp. {out}"
