#!/bin/sh
# @feature architecture-tooling
# @spec docs/features/architecture-tooling.md
set -eu
cd "$(dirname "$0")/.."
git config core.hooksPath .githooks

