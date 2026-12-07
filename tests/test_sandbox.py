"""The code tool's tests use a stand-in for Docker, so they run anywhere:

    python -m pytest tests/test_sandbox.py

These checks cover the Docker command, resource limits, and timeout cleanup.
"""
import subprocess

from friday import sandbox
from friday.sandbox import capped, run_code


class FakeDocker:
    """Stands in for subprocess.run: records every command, and plays a finished run or one that never ends."""

    def __init__(self, hang=False):
        self.calls, self.hang = [], hang

    def __call__(self, argv, **kw):
        self.calls.append((list(argv), kw))
        if self.hang and argv[1] == "run":
            raise subprocess.TimeoutExpired(argv, kw.get("timeout"))
        return subprocess.CompletedProcess(argv, 3, stdout="4\n", stderr="careful\n")


def flag(flags, name):
    return flags[flags.index(name) + 1] if name in flags and flags.index(name) + 1 < len(flags) else None


def test_every_door_has_its_flag():
    f = sandbox.FLAGS
    missing = [name for name, ok in (
        ("--network none", flag(f, "--network") == "none"), ("--memory 256m", flag(f, "--memory") == "256m"),
        ("--memory-swap 256m", flag(f, "--memory-swap") == "256m"),
        ("--cpus 1", flag(f, "--cpus") == "1"),
        ("--pids-limit 64", flag(f, "--pids-limit") == "64"),
        ("--user 65534:65534", flag(f, "--user") == "65534:65534"), ("--read-only", "--read-only" in f),
        ("--tmpfs /tmp", flag(f, "--tmpfs") == "/tmp"), ("--cap-drop ALL", flag(f, "--cap-drop") == "ALL"),
        ("--security-opt no-new-privileges", flag(f, "--security-opt") == "no-new-privileges"),
        ("--rm", "--rm" in f), ("-i", "-i" in f)) if not ok]
    assert not missing, f"Sandbox restrictions are missing: {', '.join(missing)}."
    assert not ({"-e", "--env", "--env-file"} & set(f)), "Host settings must not be passed into the sandbox."
    assert not ({"-v", "--volume", "--mount"} & set(f)), "Host files must not be mounted into the sandbox."


def test_the_time_limit_is_capped():
    got = [capped(3), capped(60), capped(0.2), capped(10 ** 1000),
           capped(float("inf")),
           capped(float("nan")), capped(True), capped(-1), capped("10")]
    assert got == [3, sandbox.MAX_SECONDS, 1, sandbox.MAX_SECONDS,
                   sandbox.DEFAULT_SECONDS,
                   sandbox.DEFAULT_SECONDS, sandbox.DEFAULT_SECONDS,
                   sandbox.DEFAULT_SECONDS, sandbox.DEFAULT_SECONDS], \
        f"Timeouts must be finite positive seconds, rounded up, and capped at {sandbox.MAX_SECONDS}. Got {got}."


def test_run_code_sends_the_code_in_and_reports_back():
    fake = FakeDocker()
    out = run_code("print(2 + 2)", timeout=3, runner=fake)
    assert fake.calls, "run_code must invoke the Docker runner."
    argv, kw = fake.calls[0]
    assert kw.get("input") == "print(2 + 2)", f"Code must be sent through stdin. Got input={kw.get('input')!r}."
    assert kw.get("capture_output") is True and kw.get("text") is True and kw.get("timeout") == 3, \
        f"Capture output as text and enforce the capped timeout. Got {sorted(kw)}."
    assert argv[:3] == ["docker", "run", "--name"] and argv[-4:] == [sandbox.IMAGE, "python", "-I", "-"], f"keep the command's start and end as given. Got {argv}."
    assert out == {"stdout": "4\n", "stderr": "careful\n", "exit_code": 3, "timed_out": False}, f"Return the process result in the documented shape. Got {out}."


def test_a_timeout_kills_the_box_not_just_the_client():
    fake = FakeDocker(hang=True)
    out = run_code("while True: pass", timeout=60, runner=fake)
    assert fake.calls and fake.calls[0][1].get("timeout") == sandbox.MAX_SECONDS, "Requested runtime must be capped."
    assert out == {"stdout": "", "stderr": "timed out", "exit_code": None, "timed_out": True}, f"A timed-out run must report its timeout. Got {out}."
    name = fake.calls[0][0][3]
    assert len(fake.calls) == 2 and fake.calls[1][0] == ["docker", "kill", name], \
        f"The timed-out container must be killed by name. Calls: {[c[0][:3] for c in fake.calls]}."
