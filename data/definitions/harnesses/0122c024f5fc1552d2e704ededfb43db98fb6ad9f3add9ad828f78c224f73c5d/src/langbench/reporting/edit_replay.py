# @feature reporting
# @spec docs/features/reporting.md
# @entrypoint audit_source_edits
# @boundary Saved prompts and raw edit answers are validated as retained JSON evidence.
"""Replay edit proofs independently of application code and legacy cohort calculators."""

import hashlib
import re
from itertools import islice
from pathlib import Path
from tempfile import TemporaryDirectory

from pydantic import TypeAdapter

from langbench.catalog.models import Case, Record
from langbench.catalog.store import Catalog
from langbench.execution.grading import Grade
from langbench.execution.submission import (
    SourceEditsPacket,
    source_edits_feedback,
    source_edits_packet,
)
from langbench.experiments.plan import Attempt, Plan, validate_plan
from langbench.experiments.runner import AttemptResult
from langbench.providers.api import SourceEditsSubmission, Turn


class EditAttemptAudit(Record):
    attempt_id: str
    status: str
    recorded: bool
    graded: bool
    applied_revisions: int
    source_sha256: tuple[str, ...]
    invalid_edit_revision: int | None
    artifact_issues: tuple[str, ...]
    initial_context_available: bool = False
    normalized_turns_available: bool = False


class SourceEditsAudit(Record):
    interaction: str = "source-edits"
    scheduled: int
    recorded: int
    graded: int
    passed: bool
    artifact_issues: tuple[str, ...]
    attempts: tuple[EditAttemptAudit, ...]


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def _grade_population(grade: Grade, cases: tuple[Case, ...]) -> None:
    _require(
        [(c.id, c.kind, c.requirement, c.expected) for c in grade.cases]
        == [(c.id, c.kind, c.requirement, c.stdout) for c in cases],
        "grade case population differs from authored cases",
    )
    _require(
        all(c.passed == (c.actual == c.expected) for c in grade.cases),
        "grade verdict differs from exact output comparison",
    )


def _replay(source: str, answer: str) -> str:
    """Independent regex-position replay; never calls the application/file writer."""
    submission = SourceEditsSubmission.model_validate_json(answer)
    for edit in submission.edits:
        edit.old.encode("utf-8")
        edit.new.encode("utf-8")
        positions = list(islice(re.finditer("(?=" + re.escape(edit.old) + ")", source), 2))
        if len(positions) != 1:
            raise ValueError("edit anchor does not have one exact current-source position")
        start = positions[0].start()
        source = source[:start] + edit.new + source[start + len(edit.old) :]
    if len(source.encode("utf-8")) > 262144:
        raise ValueError("replayed source exceeds256KiB")
    return source


def _audit_attempt(
    plan: Plan, attempt: Attempt, catalog: Catalog, directory: Path, result: AttemptResult
) -> EditAttemptAudit:
    _require(
        result.attempt == attempt
        and (result.image, result.catalog_digest, result.harness_digest)
        == (plan.image, plan.catalog_digest, plan.harness_digest),
        "frozen identity mismatch",
    )
    _require(
        result.tool_calls == 0 and not any(turn.calls for turn in result.turns),
        "source-edit attempt contains tool calls",
    )
    _require(
        all(turn.model == plan.config.models[attempt.model].model for turn in result.turns),
        "served model differs from plan",
    )
    turns_path = directory / "turns.json"
    if turns_path.exists():
        saved_turns = TypeAdapter(tuple[Turn, ...]).validate_json(turns_path.read_bytes())
        _require(saved_turns == result.turns, "normalized turns differ from result")
    else:
        _require(
            not result.turns
            and result.status
            in ("budget_exhausted", "provider_error", "infrastructure_error", "submission_error"),
            "returned turns lack their normalized transcript",
        )
    _require(
        len(result.turns) <= plan.config.budget.max_turns
        and (result.status != "completed" or len(result.turns) == plan.config.budget.max_turns),
        "revision opportunity count differs from plan",
    )
    variant = catalog.variant(attempt.variant)
    task = catalog.task(variant.task)
    initial_path = directory / "prompt.txt"
    if not initial_path.exists():
        _require(
            not result.turns
            and result.grade is None
            and result.source_digest is None
            and not (directory / "submission.txt").exists()
            and not (directory / "revisions").exists()
            and result.status in ("infrastructure_error", "submission_error", "provider_error"),
            "missing initial context after a source interaction started",
        )
        return EditAttemptAudit(
            attempt_id=attempt.id,
            status=result.status,
            recorded=True,
            graded=False,
            applied_revisions=0,
            source_sha256=(),
            invalid_edit_revision=None,
            artifact_issues=(),
            normalized_turns_available=turns_path.exists(),
        )
    initial = initial_path.read_bytes()
    _require(
        hashlib.sha256(initial).hexdigest() == result.prompt_digest,
        "initial prompt digest mismatch",
    )
    with TemporaryDirectory(prefix="langbench-edit-replay-") as temporary:
        workspace = Path(temporary) / "work"
        catalog.materialize(variant, workspace)
        expected_initial = source_edits_packet(catalog, variant, workspace).encode()
    _require(
        initial == expected_initial, "initial context is not the exact complete public edit packet"
    )
    packet = SourceEditsPacket.model_validate_json(initial)
    source = next(item.content for item in packet.files if item.path == variant.source)
    expected_prompt = initial
    revision_root = directory / "revisions"
    revision_names = (
        {path.name for path in revision_root.iterdir()} if revision_root.exists() else set()
    )
    expected_names = {str(index) for index in range(1, len(result.turns) + 1)}
    pending_name = str(len(result.turns) + 1)
    pending = (
        revision_names == expected_names | {pending_name} and result.status == "provider_error"
    )
    _require(revision_names == expected_names or pending, "revision directory inventory differs")
    hashes: list[str] = []
    invalid_revision = None
    for index, turn in enumerate(result.turns, 1):
        revision = revision_root / str(index)
        _require(
            (revision / "prompt.txt").read_bytes() == expected_prompt,
            "revision prompt differs from preceding public-only feedback",
        )
        answer = (revision / "edits.json").read_bytes()
        _require(answer == turn.text.encode("utf-8"), "raw edits differ from normalized answer")
        names = {path.name for path in revision.iterdir()}
        if turn.termination != "complete":
            _require(
                index == len(result.turns)
                and result.grade is None
                and result.status == turn.termination
                and names == {"prompt.txt", "edits.json"},
                "noncomplete edit answer was applied or graded",
            )
            break
        try:
            next_source = _replay(source, turn.text)
        except (ValueError, UnicodeError):
            _require(
                index == len(result.turns)
                and result.status == "submission_error"
                and result.grade is None
                and result.source_digest is None
                and not (directory / "submission.txt").exists()
                and names == {"prompt.txt", "edits.json"},
                "invalid edits did not fail closed without source fallback",
            )
            invalid_revision = index
            break
        source = next_source
        source_hash = hashlib.sha256(source.encode()).hexdigest()
        _require(
            (revision / "source.txt").read_bytes() == source.encode(),
            "reconstructed full source differs from independent replay",
        )
        _require(
            (revision / "source.sha256").read_text().strip() == source_hash,
            "reconstructed source digest mismatch",
        )
        hashes.append(source_hash)
        public_path = revision / "public-grade.json"
        if not public_path.exists():
            _require(
                index == len(result.turns)
                and result.status == "infrastructure_error"
                and result.grade is None
                and names == {"prompt.txt", "edits.json", "source.txt", "source.sha256"},
                "valid edit revision lacks its public feedback proof",
            )
            break
        public = Grade.model_validate_json(public_path.read_bytes())
        _grade_population(public, task.examples)
        _require(
            names
            == {"prompt.txt", "edits.json", "source.txt", "source.sha256", "public-grade.json"},
            "valid edit revision proof inventory differs",
        )
        expected_prompt = source_edits_feedback(public, source_hash).encode()
    if pending:
        pending_path = revision_root / pending_name
        _require(
            {path.name for path in pending_path.iterdir()} == {"prompt.txt"}
            and (pending_path / "prompt.txt").read_bytes() == expected_prompt,
            "failed request pending prompt differs or has invented response evidence",
        )
    final_path = directory / "submission.txt"
    if result.grade is not None or final_path.exists() or result.source_digest is not None:
        _require(
            bool(hashes) and invalid_revision is None,
            "final source exists without a valid final replay",
        )
        _require(
            final_path.read_bytes() == source.encode() and result.source_digest == hashes[-1],
            "final submission differs from replay",
        )
    if result.grade is not None:
        _require(
            result.status in ("completed", "budget_exhausted"),
            "ungraded terminal outcome contains executable grade",
        )
        _grade_population(result.grade, task.cases)
    elif result.status in ("completed", "budget_exhausted") and hashes:
        raise ValueError("delivered valid source lacks final grade")
    return EditAttemptAudit(
        attempt_id=attempt.id,
        status=result.status,
        recorded=True,
        graded=result.grade is not None,
        applied_revisions=len(hashes),
        source_sha256=tuple(hashes),
        invalid_edit_revision=invalid_revision,
        artifact_issues=(),
        initial_context_available=True,
        normalized_turns_available=turns_path.exists(),
    )


def audit_source_edits(plan: Plan, catalog: Catalog, directory: Path) -> SourceEditsAudit:
    """Audit every scheduled edit attempt using saved evidence, never executing it."""
    validate_plan(plan, catalog)
    if plan.config.interaction != "source-edits":
        raise ValueError("edit replay requires a prospectively frozen source-edits plan")
    rows = []
    for attempt in plan.attempts:
        path = directory / attempt.id / "result.json"
        if not path.is_file():
            rows.append(
                EditAttemptAudit(
                    attempt_id=attempt.id,
                    status="missing",
                    recorded=False,
                    graded=False,
                    applied_revisions=0,
                    source_sha256=(),
                    invalid_edit_revision=None,
                    artifact_issues=("missing result",),
                )
            )
            continue
        result = None
        try:
            result = AttemptResult.model_validate_json(path.read_bytes())
            row = _audit_attempt(plan, attempt, catalog, path.parent, result)
        except (ValueError, UnicodeError, OSError, StopIteration) as failure:
            message = str(failure) if type(failure) is ValueError else type(failure).__name__
            row = EditAttemptAudit(
                attempt_id=attempt.id,
                status=result.status if result else "artifact_error",
                recorded=True,
                graded=False,
                applied_revisions=0,
                source_sha256=(),
                invalid_edit_revision=None,
                artifact_issues=(message,),
            )
        rows.append(row)
    expected_ids = {attempt.id for attempt in plan.attempts}
    issues = tuple(
        f"unplanned result directory: {path.parent.name}"
        for path in sorted(directory.glob("*/result.json"))
        if path.parent.name not in expected_ids
    )
    if len(expected_ids) != len(plan.attempts):
        issues += ("duplicate scheduled attempt identities",)
    return SourceEditsAudit(
        scheduled=len(plan.attempts),
        recorded=sum(row.recorded for row in rows),
        graded=sum(row.graded for row in rows),
        passed=not issues
        and len(expected_ids) == len(plan.attempts)
        and all(not row.artifact_issues for row in rows),
        artifact_issues=issues,
        attempts=tuple(rows),
    )
