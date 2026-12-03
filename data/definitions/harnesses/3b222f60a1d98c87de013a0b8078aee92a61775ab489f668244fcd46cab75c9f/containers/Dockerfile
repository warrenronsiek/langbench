# @feature execution
# @spec docs/features/execution.md
FROM debian:bookworm-slim@sha256:99c0b25c46d0214d5a2091092e7908907dcaecd6a962cde0ac700acee222b6f3
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 nodejs rustc gcc libc6-dev coreutils ca-certificates \
    && rm -rf /var/lib/apt/lists/*
ENV HOME=/tmp PYTHONDONTWRITEBYTECODE=1
WORKDIR /work
CMD ["/bin/sh"]

