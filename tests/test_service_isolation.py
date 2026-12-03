# @feature architecture-tooling
# @spec docs/features/architecture-tooling.md
"""Unit tests cannot accidentally launch the authenticated Codex process."""

import subprocess

import pytest


@pytest.mark.parametrize("program", ["codex", "codex-aarch64-apple-darwin"])
def test_tests_reject_live_codex_run_and_process_launch(program: str) -> None:
    with pytest.raises(AssertionError, match="mock Codex"):
        subprocess.run([program, "--version"], check=False, capture_output=True)
    with pytest.raises(AssertionError, match="mock Codex"):
        with subprocess.Popen([program, "--version"], stdout=subprocess.DEVNULL) as child:
            child.wait(timeout=10)
