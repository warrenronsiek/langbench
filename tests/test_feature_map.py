# @feature architecture-tooling
# @spec docs/features/architecture-tooling.md
from pathlib import Path


def test_feature_map_reports_missing_annotations_and_untyped_functions(tmp_path: Path) -> None:
    from scripts.feature_map import inspect_repository

    source = tmp_path / "src"
    source.mkdir()
    (source / "bad.py").write_text("def ambiguous(value):\n    return value\n")
    entries, errors = inspect_repository(tmp_path)
    assert len(entries) == 1
    assert any("missing @feature" in error for error in errors)
    assert any("untyped parameter" in error for error in errors)
    assert any("untyped return" in error for error in errors)
