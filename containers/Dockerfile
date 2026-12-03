# @feature execution
# @spec docs/features/execution.md
FROM debian:trixie-slim@sha256:f6b08b09a05725f9431502d3b5714f5c4576e82c1a84fa1debe0c24a7e0c3ec4
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 nodejs rustc gcc libc6-dev coreutils ca-certificates \
    && rm -rf /var/lib/apt/lists/*
ENV HOME=/tmp PYTHONDONTWRITEBYTECODE=1
WORKDIR /work
CMD ["/bin/sh"]

