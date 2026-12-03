# @feature execution
# @spec docs/features/execution.md
"""Exact edit application is atomic and preserves the sole editable UTF-8 file."""

import json
from pathlib import Path

import pytest

from langbench.execution.edits import apply_source_edits
from langbench.providers.api import SourceEditsSubmission


def edits(*changes: tuple[str, str]) -> SourceEditsSubmission:
    return SourceEditsSubmission.model_validate_json(
        json.dumps({"edits": [{"old": old, "new": new} for old, new in changes]})
    )


def test_ordered_exact_edits_preserve_utf8_and_crlf(tmp_path: Path) -> None:
    path = tmp_path / "solution.py"
    path.write_bytes("alpha\r\nβeta\r\n".encode())
    result = apply_source_edits(path, edits(("alpha", "gamma"), ("gamma\r\nβ", "δ")))
    assert result == "δeta\r\n"
    assert path.read_bytes() == result.encode()


@pytest.mark.parametrize(
    "changes",
    [
        (("missing", "new"),),
        (("a", "new"),),
        (("aa", "new"),),
        (("aaa", "first"), ("missing", "second")),
        (("aaa", "first"), ("aab", "second")),
    ],
)
def test_nonunique_missing_and_later_overlap_failure_roll_back_all_edits(
    tmp_path: Path, changes: tuple[tuple[str, str], ...]
) -> None:
    path = tmp_path / "solution.py"
    original = b"aaab\r\n"
    path.write_bytes(original)
    with pytest.raises(ValueError, match="exactly once"):
        apply_source_edits(path, edits(*changes))
    assert path.read_bytes() == original
    assert list(tmp_path.iterdir()) == [path]


def test_empty_edits_do_not_rewrite_unchanged_source(tmp_path: Path) -> None:
    path = tmp_path / "solution.py"
    path.write_bytes(b"unchanged\r\n")
    before = path.stat()
    assert apply_source_edits(path, edits()) == "unchanged\r\n"
    after = path.stat()
    assert (before.st_ino, before.st_mtime_ns) == (after.st_ino, after.st_mtime_ns)


@pytest.mark.parametrize(
    "answer",
    [
        "not JSON",
        '{"edits":[{"old":"","new":"a"}]}',
        '{"edits":[{"old":"a","new":1}]}',
        '{"edits":[],"source":"x"}',
        '{"edits":[{"old":"a","new":"x","path":"other"}]}',
    ],
)
def test_edits_schema_rejects_malformed_or_ambiguous_shapes(answer: str) -> None:
    with pytest.raises(ValueError):
        SourceEditsSubmission.model_validate_json(answer)


@pytest.mark.parametrize("replacement", ["é" * 131073, "\ud800"])
def test_result_utf8_and_byte_limit_are_checked_before_write(
    tmp_path: Path, replacement: str
) -> None:
    path = tmp_path / "solution.py"
    path.write_bytes(b"old")
    with pytest.raises((ValueError, UnicodeError)):
        apply_source_edits(path, edits(("old", replacement)))
    assert path.read_bytes() == b"old"


def test_result_at_exact_byte_limit_is_valid(tmp_path: Path) -> None:
    path = tmp_path / "solution.py"
    path.write_bytes(b"old")
    result = apply_source_edits(path, edits(("old", "é" * 131072)))
    assert len(result.encode()) == path.stat().st_size == 262144
