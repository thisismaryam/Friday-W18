# Week 18 build notes

## What runs in which box

Docker Compose starts the FRIDAY Python process and mounts the `friday-data` named volume at `/data` for SQLite. The sandbox is not a service with shared state: each generated program gets a new `python:3.12-slim` container, receives code through stdin, and is removed after it exits. No host paths or FRIDAY environment variables are passed to that container.

## Five doors

`tests/test_escape.py` attempts network access, prints environment variables to look for the test canary, runs beyond its timeout, allocates more memory than the limit, checks that temporary writes do not survive a second run, and attempts a write outside `/tmp`. The network and filesystem cases are the first checks to run when Docker is available. The Docker daemon was not running during this work, so container escape results have not been verified locally.

## Build cache measurement

Not measured in this environment. Record cold and warm build times on the same machine before publishing a performance number:

| Build | Time |
|---|---:|
| Before dependency-layer ordering | Not measured |
| After dependency-layer ordering | Not measured |

The Dockerfile copies `requirements.txt` and installs dependencies before copying application files, so source-only edits can reuse the dependency layer. Do not treat a claimed speedup as measured until both builds have been timed.

## CI evidence

The `boxes` workflow is configured to run on pushes and pull requests. PR #1 has completed failed `boxes` checks on its network-door test. Before treating a release as proven, confirm the `boxes` run for the current `main` commit is green; an older successful run does not cover new changes.
