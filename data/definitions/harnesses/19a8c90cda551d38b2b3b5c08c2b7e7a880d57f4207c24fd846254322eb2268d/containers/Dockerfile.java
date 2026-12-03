# @feature execution
# @spec docs/features/execution.md
FROM langbench-runtime:pilot
RUN apt-get update && apt-get install -y --no-install-recommends --no-upgrade \
    openjdk-21-jdk-headless \
    && rm -rf /var/lib/apt/lists/*
