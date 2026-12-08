# Week 18 Notes

## What broke first
The first thing that broke was the timeout test in the sandbox. I initially didn't use `docker kill`, so when the Python timeout triggered, the docker client stopped, but the container kept running in the background forever. I fixed it by adding the `docker kill <name>` command inside the `TimeoutExpired` exception block.

## Build time before and after reordering
When I first wrote the Dockerfile, I copied all the code first, then ran `pip install`. Every time I changed a line of code, it took ~20 seconds to reinstall the packages.
After moving the `COPY requirements.txt` and `RUN pip install` to happen *before* `COPY . .`, the packages are cached. My rebuild time dropped from ~20 seconds to ~1.5 seconds.