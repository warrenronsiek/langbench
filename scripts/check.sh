#!/bin/sh
# @feature architecture-tooling
# @spec docs/features/architecture-tooling.md
set -eu
cd "$(dirname "$0")/.."
uv sync --locked --quiet
uv run --no-sync ruff check .
uv run --no-sync ruff format --check .
uv run --no-sync mypy
uv run --no-sync python scripts/feature_map.py --lint
uv run --no-sync pytest
if [ "${1:-}" = integration ]; then
    uv run --no-sync pytest -m integration
fi
git diff --check

