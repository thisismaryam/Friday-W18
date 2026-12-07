"""Scan every reachable commit for common credential formats without printing matches."""

import subprocess
import sys

TOKEN_PATTERN = (
    r"(sk-[A-Za-z0-9]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|"
    r"github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|"
    r"AIza[0-9A-Za-z_-]{35}|xox[baprs]-[A-Za-z0-9-]{20,}|"
    r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----)"
)


def main():
    commits = subprocess.run(
        ["git", "rev-list", "--all"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.splitlines()
    findings = set()

    for commit in commits:
        result = subprocess.run(
            ["git", "grep", "-I", "-l", "-E", TOKEN_PATTERN, commit, "--", "."],
            capture_output=True,
            text=True,
        )
        if result.returncode not in (0, 1):
            raise RuntimeError(result.stderr.strip() or "git grep failed")
        if result.returncode == 0:
            for match in result.stdout.splitlines():
                _, path = match.split(":", 1)
                findings.add((commit[:12], path))

    if findings:
        print("Potential credentials found in reachable Git history:")
        for commit, path in sorted(findings):
            print(f"{commit}: {path}")
        return 1

    print(f"Scanned {len(commits)} commits; no common credential formats found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
