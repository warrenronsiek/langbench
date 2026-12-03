# @feature reporting
# @spec docs/features/reporting.md
# @boundary Synthetic complete attempt artifacts, without providers or candidate execution.
"""A separate replay auditor verifies every ordered edit and full source invariant."""

import json
from pathlib import Path
from shutil import copytree

import httpx
import pytest

from langbench.catalog.models import Case
from langbench.catalog.store import Catalog
from langbench.execution.grading import Grade
from langbench.experiments import runner
from langbench.experiments.plan import ExperimentConfig, Plan, freeze
from langbench.providers.api import ToolResult, Turn
from langbench.reporting.edit_replay import audit_source_edits


def saved_edit_attempt(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    bad_answer: str | None = None,
    startup_error: RuntimeError | None = None,
) -> tuple[Plan, Catalog, Path]:
    root = tmp_path / "catalog"
    copytree(Path("tasks/ledger"), root / "ledger")
    task_path = root / "ledger/task.json"
    task = json.loads(task_path.read_text())
    task["examples"] = [
        dict(id="public", kind="feature", requirement="public", stdin="PUBLIC", stdout="VISIBLE")
    ]
    task_path.write_text(json.dumps(task))
    catalog = Catalog(root)
    variant = catalog.variant("ledger/python/descriptive")
    original = (catalog.directory(variant) / "starter" / variant.source).read_bytes().decode()
    config = ExperimentConfig.model_validate(
        dict(
            name="edit-replay",
            interaction="source-edits",
            variants=[variant.id],
            repetitions=1,
            models={"probe": dict(provider="responses", model="fake")},
            budget=dict(max_turns=3, max_seconds=600),
        )
    )
    plan = freeze(config, catalog, "sha256:mock")
    answers = [
        json.dumps(dict(edits=[dict(old=original, new="first\r\n")])),
        bad_answer or json.dumps(dict(edits=[dict(old="first", new="second")])),
        '{"edits":[]}',
    ]

    class Session:
        trace: list[object] = []
        index = 0

        def turn(
            self,
            prompt: str,
            results: tuple[ToolResult, ...],
            max_output: int | None,
            timeout: float,
        ) -> Turn:
            answer = answers[self.index]
            self.index += 1
            self.trace.append(dict(request=prompt, response=answer))
            return Turn(
                text=answer,
                calls=(),
                usage=None,
                model="fake",
                stop="complete",
                termination="complete",
            )

        def close(self) -> None:
            pass

    def grade_for(cases: tuple[Case, ...]) -> Grade:
        command = dict(status="exited", exit_code=0, stdout="", stderr="", seconds=0)
        return Grade.model_validate(
            dict(
                build=command,
                execution=command,
                protocol_error=None,
                cases=[
                    dict(
                        id=c.id,
                        kind=c.kind,
                        requirement=c.requirement,
                        expected=c.stdout,
                        actual=c.stdout,
                        passed=True,
                    )
                    for c in cases
                ],
            )
        )

    monkeypatch.setattr(runner, "create_session", lambda *args: Session())

    def sandbox(_image: str, output_limit: int) -> object:
        if startup_error is not None:
            raise startup_error
        return object()

    monkeypatch.setattr(runner, "DockerSandbox", sandbox)
    monkeypatch.setattr(
        runner, "public_feedback", lambda *args: grade_for(catalog.task(variant.task).examples)
    )
    monkeypatch.setattr(runner, "grade", lambda *args: grade_for(catalog.task(variant.task).cases))
    attempts = tmp_path / "attempts"
    with httpx.Client(transport=httpx.MockTransport(lambda _: httpx.Response(500))) as client:
        runner.run_attempt(
            plan, plan.attempts[0], catalog, attempts / plan.attempts[0].id, "", client
        )
    return plan, catalog, attempts


def test_replay_verifies_three_applications_raw_answers_and_exact_final_source(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    plan, catalog, attempts = saved_edit_attempt(tmp_path, monkeypatch)
    report = audit_source_edits(plan, catalog, attempts)
    assert report.passed and report.scheduled == report.recorded == report.graded == 1
    assert report.attempts[0].applied_revisions == 3
    assert report.attempts[0].invalid_edit_revision is None


@pytest.mark.parametrize("bad", ["malformed JSON", '{"edits":[{"old":"missing","new":"x"}]}'])
def test_replay_accepts_explicit_ungraded_invalid_edit_without_fallback(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, bad: str
) -> None:
    plan, catalog, attempts = saved_edit_attempt(tmp_path, monkeypatch, bad)
    report = audit_source_edits(plan, catalog, attempts)
    assert report.passed and report.graded == 0
    assert report.attempts[0].status == "submission_error"
    assert report.attempts[0].applied_revisions == 1
    assert report.attempts[0].invalid_edit_revision == 2


@pytest.mark.parametrize(
    "name", ["edits.json", "source.txt", "source.sha256", "prompt.txt", "public-grade.json"]
)
def test_replay_detects_each_tampered_revision_proof(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    plan, catalog, attempts = saved_edit_attempt(tmp_path, monkeypatch)
    revision = attempts / plan.attempts[0].id / "revisions/2"
    (revision / name).write_bytes(b"tampered")
    report = audit_source_edits(plan, catalog, attempts)
    assert not report.passed and report.attempts[0].artifact_issues
    assert report.attempts[0].status == "completed", (
        "an audit issue must not overwrite observed status"
    )


def test_replay_cli_writes_new_derived_report_without_model_or_candidate_calls(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from langbench.cli import main

    plan, catalog, attempts = saved_edit_attempt(tmp_path, monkeypatch)
    plan_path = tmp_path / "plan.json"
    plan_path.write_text(plan.model_dump_json())
    output = tmp_path / "replay.json"
    assert (
        main(
            [
                "--tasks",
                str(catalog.root),
                "audit-edits",
                str(plan_path),
                str(attempts),
                "--output",
                str(output),
            ]
        )
        == 0
    )
    assert json.loads(output.read_text())["passed"]
    assert (
        main(
            [
                "--tasks",
                str(catalog.root),
                "audit-edits",
                str(plan_path),
                str(attempts),
                "--output",
                str(output),
            ]
        )
        == 1
    )


def test_replay_reports_foreign_result_without_dropping_scheduled_denominator(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    plan, catalog, attempts = saved_edit_attempt(tmp_path, monkeypatch)
    foreign = attempts / "foreign" / "result.json"
    foreign.parent.mkdir()
    foreign.write_text("{}")
    report = audit_source_edits(plan, catalog, attempts)
    assert not report.passed and report.scheduled == report.recorded == 1
    assert report.artifact_issues == ("unplanned result directory: foreign",)


def test_replay_accepts_zero_turn_budget_stop_without_inventing_turn_evidence(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    class Clock:
        calls = 0

        def monotonic(self) -> float:
            self.calls += 1
            return 0 if self.calls == 1 else 601

    monkeypatch.setattr(runner, "time", Clock())
    plan, catalog, attempts = saved_edit_attempt(tmp_path, monkeypatch)
    directory = attempts / plan.attempts[0].id
    assert not (directory / "turns.json").exists()
    report = audit_source_edits(plan, catalog, attempts)
    assert report.passed and report.graded == 0
    row = report.attempts[0]
    assert row.status == "budget_exhausted" and row.applied_revisions == 0
    assert row.initial_context_available and not row.normalized_turns_available


def test_replay_records_startup_infrastructure_failure_without_claiming_context(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    plan, catalog, attempts = saved_edit_attempt(
        tmp_path, monkeypatch, startup_error=RuntimeError("Docker unavailable")
    )
    report = audit_source_edits(plan, catalog, attempts)
    assert report.passed and report.graded == 0
    row = report.attempts[0]
    assert row.status == "infrastructure_error" and row.applied_revisions == 0
    assert not row.initial_context_available and not row.normalized_turns_available
