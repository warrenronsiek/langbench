# @feature reporting
# @spec docs/features/reporting.md
# @boundary Synthetic matched business coordinates test population and tool-interface controls.
import hashlib
import json
from pathlib import Path

import pytest

from langbench.catalog.models import Language, ProblemDomain, Representation
from scripts.continuation_analysis import SavedSnapshot
from scripts.source_control_analysis import Observation, Report, summarize
from scripts.source_control_report import Baseline, business_pairs, write_report


def fresh(identifier: str = "fresh", correct: bool | None = True) -> Observation:
    return Observation(
        id=identifier,
        arm="no-implementation-checked-openrouter",
        population="no-implementation",
        transport="openrouter",
        feedback="checked",
        model="probe",
        task="business-orders",
        domain=ProblemDomain.BUSINESS,
        language=Language.PYTHON,
        representation=Representation.NO_IMPLEMENTATION,
        repetition=0,
        recorded=True,
        graded=correct is not None,
        status="completed",
        source_correct=correct,
        program_outcome="ungraded" if correct is None else "exact_success",
    )


def baseline(source: str, **changes: object) -> Baseline:
    data = {
        "id": source,
        "model": "probe",
        "task": "business-orders",
        "language": "python",
        "feedback": "checked",
        "representation": source,
        "repetition": 0,
        "transport": "openrouter",
        "interaction": "agentic-shell",
        "recorded": True,
        "graded": True,
        "source_correct": False,
        "status": "completed",
    }
    return Baseline.model_validate({**data, **changes})


def test_business_pairs_preserve_ungraded_and_separate_shell_confound() -> None:
    pairs = business_pairs([fresh(correct=None)], [baseline("plain"), baseline("golfed")])
    assert len(pairs) == 2
    assert {p.comparability for p in pairs} == {"legacy-shell-confounded"}
    assert all(not p.both_graded and p.fresh_correct is None for p in pairs)
    assert {(p.baseline_id, p.fresh_id) for p in pairs} == {("plain", "fresh"), ("golfed", "fresh")}


def test_missing_or_duplicate_business_coordinate_cannot_be_invented() -> None:
    with pytest.raises(ValueError, match="populations"):
        business_pairs([fresh()], [baseline("plain"), baseline("golfed", repetition=1)])
    with pytest.raises(ValueError, match="Duplicate"):
        business_pairs([fresh()], [baseline("plain"), baseline("plain"), baseline("golfed")])


def test_unexpected_shell_exposure_is_rejected_instead_of_called_matched() -> None:
    current = fresh().model_copy(update={"feedback": "raw"})
    with pytest.raises(ValueError, match="interface"):
        business_pairs(
            [current], [baseline("plain", feedback="raw"), baseline("golfed", feedback="raw")]
        )
    pairs = business_pairs(
        [current],
        [
            baseline("plain", feedback="raw", interaction="workspace-edit"),
            baseline("golfed", feedback="raw", interaction="workspace-edit"),
        ],
    )
    assert all(p.comparability == "file-interface-matched-historical" for p in pairs)


def test_partial_report_cannot_create_official_human_report(tmp_path: Path) -> None:
    final = tmp_path / "partial"
    final.mkdir()
    report = Report(
        snapshot_mode="partial",
        totals=summarize([]),
        arms={},
        groups=(),
        contrasts=(),
        interpretation="unfinished",
    )
    (final / "report.json").write_text(report.model_dump_json())
    (final / "attempts.json").write_text("[]")
    output = tmp_path / "official"
    with pytest.raises(ValueError, match="6000 closed"):
        write_report(
            final,
            tmp_path / "study",
            tmp_path / "api",
            tmp_path / "haiku",
            tmp_path / "legacy-catalog",
            tmp_path / "java-catalog",
            output,
        )
    assert not output.exists()


def test_parent_id_swap_cannot_preserve_approval_by_preserving_totals(tmp_path: Path) -> None:
    from scripts.source_control_report import ParentVersion, read_parent_table

    report, rows, inventory = (
        tmp_path / n for n in ("report.json", "attempts.json", "inputs.json")
    )
    report.write_text('{"correct":1}')
    rows.write_text('[{"id":"first","correct":true},{"id":"second","correct":false}]')
    inventory.write_text("[]")
    approved = ParentVersion(
        report_sha256=hashlib.sha256(report.read_bytes()).hexdigest(),
        rows_sha256=hashlib.sha256(rows.read_bytes()).hexdigest(),
        inventory_sha256=hashlib.sha256(inventory.read_bytes()).hexdigest(),
    )
    assert read_parent_table(tmp_path, approved, SavedSnapshot())[1] == rows.read_bytes()
    data = json.loads(rows.read_bytes())
    data[0]["id"], data[1]["id"] = data[1]["id"], data[0]["id"]
    rows.write_text(json.dumps(data))
    assert sum(r["correct"] for r in data) == 1
    with pytest.raises(ValueError, match="Historical table version"):
        read_parent_table(tmp_path, approved, SavedSnapshot())
