# @feature architecture-tooling
# @spec docs/features/architecture-tooling.md
"""Recorded bytes and historical source stay outside current harness rewrites."""

import shutil
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]


def test_git_keeps_recorded_line_endings_byte_exact(tmp_path: Path) -> None:
    attributes = PROJECT / ".gitattributes"
    if attributes.exists():
        shutil.copyfile(attributes, tmp_path / ".gitattributes")
    measurement = tmp_path / "data/recorded/results.jsonl"
    measurement.parent.mkdir(parents=True)
    original = b'{"case":"first"}\r\n{"case":"second"}\r\n'
    measurement.write_bytes(original)
    for arguments in (
        ("init", "--quiet"),
        ("config", "core.autocrlf", "input"),
        ("config", "core.safecrlf", "false"),
        ("add", "data/recorded/results.jsonl"),
    ):
        subprocess.run(["git", "-C", str(tmp_path), *arguments], check=True, capture_output=True)
    stored = subprocess.run(
        ["git", "-C", str(tmp_path), "show", ":data/recorded/results.jsonl"],
        check=True,
        capture_output=True,
    ).stdout
    assert stored == original


def test_historical_harness_snapshots_are_not_current_lint_inputs(tmp_path: Path) -> None:
    shutil.copyfile(PROJECT / "pyproject.toml", tmp_path / "pyproject.toml")
    source = tmp_path / "src/current.py"
    source.parent.mkdir()
    source.write_text("CURRENT = 1\n")
    historical = tmp_path / "data/definitions/harnesses/recorded/src/langbench/old.py"
    historical.parent.mkdir(parents=True)
    historical.write_text("historical source must remain byte-for-byte as recorded\n")
    discovered = subprocess.run(
        [sys.executable, "-m", "ruff", "check", "--show-files", str(tmp_path)],
        check=True,
        capture_output=True,
        text=True,
        cwd=tmp_path,
    ).stdout.splitlines()
    assert str(source) in discovered
    assert str(historical) not in discovered
