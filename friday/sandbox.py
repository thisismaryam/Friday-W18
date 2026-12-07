import math
import secrets
import subprocess

IMAGE = "python:3.12-slim"
MAX_SECONDS = 10
DEFAULT_SECONDS = 5

# Container restrictions for untrusted generated code.
FLAGS = [
    "--rm",
    "-i",
    "--network", "none",
    "--memory", "256m",
    "--memory-swap", "256m",
    "--cpus", "1",
    "--pids-limit", "64",
    "--user", "65534:65534",
    "--read-only",
    "--tmpfs", "/tmp",
    "--cap-drop", "ALL",
    "--security-opt", "no-new-privileges",
]


def capped(timeout):
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or timeout <= 0:
        return DEFAULT_SECONDS
    if isinstance(timeout, float) and not math.isfinite(timeout):
        return DEFAULT_SECONDS
    return min(math.ceil(timeout), MAX_SECONDS)


def run_code(code, timeout=DEFAULT_SECONDS, runner=subprocess.run):
    seconds = capped(timeout)
    name = "friday-job-" + secrets.token_hex(4)
    argv = ["docker", "run", "--name", name] + \
        FLAGS + [IMAGE, "python", "-I", "-"]

    try:
        p = runner(argv, input=code, capture_output=True,
                   text=True, timeout=seconds)
    except subprocess.TimeoutExpired:
        runner(["docker", "kill", name], capture_output=True, text=True)
        return {
            "stdout": "",
            "stderr": "timed out",
            "exit_code": None,
            "timed_out": True,
        }

    return {
        "stdout": p.stdout,
        "stderr": p.stderr,
        "exit_code": p.returncode,
        "timed_out": False,
    }
