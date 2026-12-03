"""Authoring invariants only; generated specimens are never executed on the host."""
import importlib.util
from pathlib import Path

import pytest

AUTHOR = Path(__file__).resolve().parents[2] / "fault_author.py"


def author():
    spec = importlib.util.spec_from_file_location("v7_fault_author", AUTHOR)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_six_matched_numeric_faults_preserve_frozen_reference_and_exact_native_context():
    module = author()
    generated, receipt = module.authored_files("r1")
    assert len(receipt["faults"]) == 6
    assert receipt["baseline_manifest_sha256"] == module.BASELINE_MANIFEST_SHA
    for fault in receipt["faults"]:
        assert set(fault["languages"]) == {"python", "javascript", "rust", "c"}
        for language, row in fault["languages"].items():
            source = module.BASELINE / language / ("solution." + module.LANGUAGES[language])
            assert generated[Path(row["reference"])] == source.read_bytes()
            assert generated[Path(row["starter"])] != source.read_bytes()
            assert row["old_engine_occurrences"] == row["new_engine_occurrences"] == 1
            assert row["changed_lines"] > 0 and row["native_diff"]
        assert all(edit["expected_occurrences"] == 1 for edit in fault["abstract_edits"])


def test_exact_edits_fail_closed_and_never_replace_ambiguous_or_missing_context():
    module = author()
    with pytest.raises(ValueError, match="exactly once"):
        module.replace_one("repeat repeat", "repeat", "changed")
    with pytest.raises(ValueError, match="exactly once"):
        module.replace_one("present", "missing", "changed")


def test_existing_candidate_bytes_cannot_be_overwritten_by_a_changed_candidate(tmp_path):
    module = author()
    path = tmp_path / "candidate.py"
    module.write_new_or_exact(path, b"first\n")
    module.write_new_or_exact(path, b"first\n")
    with pytest.raises(ValueError, match="Preserve"):
        module.write_new_or_exact(path, b"second\n")
    assert path.read_bytes() == b"first\n"


def test_prospective_r2_preserves_original_and_substitutes_only_explicit_amendment():
    module = author()
    _, old = module.authored_files("r1")
    _, new = module.authored_files("r2")
    assert {f["id"] for f in old["faults"]} - {f["id"] for f in new["faults"]} == {"live-wind-reconciliation"}
    assert {f["id"] for f in new["faults"]} - {f["id"] for f in old["faults"]} == {"callback-extent-lifetime"}
    for row in old["faults"]:
        if row["id"] == "live-wind-reconciliation":
            continue
        changed = next(f for f in new["faults"] if f["id"] == row["id"])
        assert {k: v for k, v in row.items() if k != "languages"} == {k: v for k, v in changed.items() if k != "languages"}
        for language in row["languages"]:
            # Revision paths differ; every actual module byte and native diff stays fixed.
            assert {k: v for k, v in row["languages"][language].items() if k not in {"reference", "starter"}} == {k: v for k, v in changed["languages"][language].items() if k not in {"reference", "starter"}}
