# @feature reporting
# @spec docs/features/reporting.md
# @boundary Synthetic saved CLI envelopes exercise accounting and matching without inference.
from decimal import Decimal
from pathlib import Path

import pytest
from pydantic import JsonValue

from scripts.continuation_analysis import SavedSnapshot
from scripts.haiku_analysis import Observation, audit_trace, compare, summarize


def row(arm: str, repetition: int, correct: bool | None) -> Observation:
    return Observation.model_validate(
        {
            "arm": arm,
            "id": f"{arm}{repetition}",
            "task": "business-quote",
            "language": "java",
            "domain": "business",
            "representation": "plain",
            "repetition": repetition,
            "status": "completed" if correct is not None else "pending",
            "recorded": correct is not None,
            "graded": correct is not None,
            "source_correct": correct,
            "program_outcome": "exact_success" if correct else "wrong_answer",
        }
    )


def test_pairs_keep_all_scheduled_coordinates_and_pending_denominator() -> None:
    rows = [
        row("checked", 0, True),
        row("raw", 1, None),
        row("raw", 0, False),
        row("checked", 1, False),
    ]
    totals = summarize(rows)
    assert (totals.scheduled, totals.recorded, totals.graded, totals.pending) == (4, 3, 3, 1)
    assert totals.billed_usd is None
    contrasts = compare(rows)
    all_pairs = next(item for item in contrasts if item.scope == "all")
    assert all_pairs.statistics.scheduled_pairs == 2
    assert all_pairs.statistics.unavailable_pairs == 1
    assert all_pairs.statistics.both_graded.left_only_success == 1
    assert all_pairs.scheduled_difference == "1/2"
    with pytest.raises(ValueError, match="Duplicate"):
        compare(rows + [row("raw", 0, True)])


def exchange() -> dict[str, JsonValue]:
    return {
        "request": '{"messages":[{"role":"user","content":"Implement feature"}]}',
        "output_token_cap": 8192,
        "exit_code": 0,
        "events": [
            {
                "type": "system",
                "subtype": "init",
                "model": "claude-haiku-5-5",
                "tools": ["StructuredOutput"],
                "apiKeySource": "none",
                "skills": [],
                "plugins": [],
                "mcp_servers": [],
            },
            {
                "type": "assistant",
                "message": {"model": "claude-haiku-5-5", "stop_reason": "tool_use"},
            },
            {
                "type": "result",
                "subtype": "success",
                "is_error": False,
                "num_turns": 2,
                "structured_output": {"actions": [], "text": "done"},
                "modelUsage": {"claude-haiku-5-5": {}},
                "total_cost_usd": "0.0012",
                "usage": {
                    "input_tokens": 9,
                    "output_tokens": 3,
                    "cache_read_input_tokens": 4,
                    "cache_creation_input_tokens": 2,
                },
            },
        ],
    }


def test_counts_cli_result_once_and_keeps_estimate_distinct_from_bill(tmp_path: Path) -> None:
    import json

    from langbench.providers.claude_cli import ClaudeCliSession

    envelope = exchange()
    path = tmp_path / "provider.json"
    path.write_text(json.dumps([envelope]))
    events = envelope["events"]
    assert isinstance(events, list)
    wire = [item for item in events if isinstance(item, dict)]
    turn = ClaudeCliSession.decode_turn(wire, "claude-haiku-5-5", 0)
    accounting = audit_trace(path, "claude-haiku-5-5", (turn,), SavedSnapshot())
    assert accounting.requests == 1
    assert accounting.known_tokens == 18
    assert accounting.input_tokens == 15
    assert accounting.output_tokens == 3
    assert accounting.cli_estimated_usd == Decimal("0.0012")
    assert accounting.billed_usd is None

    init = wire[0]
    init["tools"] = ["StructuredOutput", "Bash"]
    path.write_text(json.dumps([{**envelope, "events": wire}]))
    with pytest.raises(ValueError, match="tool inventory"):
        audit_trace(path, "claude-haiku-5-5", (turn,), SavedSnapshot())


def test_missing_trace_never_invents_zero_usage_or_charge(tmp_path: Path) -> None:
    accounting = audit_trace(tmp_path / "missing.json", "claude-haiku-5-5", (), SavedSnapshot())
    assert not accounting.trace_available
    assert accounting.cli_estimated_usd is None
    assert accounting.billed_usd is None
    assert summarize([row("raw", 0, None)]).unavailable_trace_rows == 1


@pytest.mark.parametrize("cumulative", (36, 35))
def test_recovery_budget_counter_must_equal_all_known_wire_usage(
    tmp_path: Path, cumulative: int
) -> None:
    import json

    from langbench.providers.claude_cli import ClaudeCliSession

    failed, succeeded = exchange(), exchange()
    events = failed["events"]
    assert isinstance(events, list)
    result = events[-1]
    assert isinstance(result, dict)
    result["is_error"] = True
    events.insert(
        -1,
        {
            "type": "assistant",
            "error": "server_error",
            "message": {"model": "<synthetic>", "stop_reason": "end_turn"},
        },
    )
    successful_events = succeeded["events"]
    assert isinstance(successful_events, list)
    turn = ClaudeCliSession.decode_turn(
        [event for event in successful_events if isinstance(event, dict)], "claude-haiku-5-5", 0
    ).model_copy(update={"cumulative_tokens": cumulative})
    path = tmp_path / "provider.json"
    path.write_text(json.dumps([failed, succeeded]))
    if cumulative != 36:
        with pytest.raises(ValueError, match="cumulative|Normalized"):
            audit_trace(path, "claude-haiku-5-5", (turn,), SavedSnapshot())
    else:
        accounting = audit_trace(path, "claude-haiku-5-5", (turn,), SavedSnapshot())
        assert accounting.known_tokens == 36
        assert accounting.requests == 2 and accounting.accepted_requests == 1


def test_lineage_retains_actual_result_id_and_rejects_different_coordinate(tmp_path: Path) -> None:
    import hashlib
    from zipfile import ZipFile

    from langbench.experiments.plan import Attempt, ExperimentConfig, Plan
    from scripts.haiku_analysis import Origin, bind_origin

    config = ExperimentConfig.model_validate(
        {
            "name": "synthetic-origin",
            "models": {"fixture": {"provider": "responses", "model": "fixture"}},
        }
    )
    old = Attempt(id="old", variant="business-quote/java/plain", model="fixture", repetition=0)
    new = old.model_copy(update={"id": "new"})
    parent = Plan(
        config=config,
        image="sha256:fixture",
        catalog_digest="fixture",
        harness_digest="old",
        attempts=(old,),
    )
    child = parent.model_copy(update={"attempts": (new,), "harness_digest": "new"})
    directory = tmp_path / "old"
    directory.mkdir()
    result_path = directory / "result.json"
    result_path.write_text('{"id":"old"}\n')
    source_path = directory / "submission.txt"
    source_path.write_text("int answer = 42;\n")
    archive_path = directory / "nexus-evidence.zip"
    with ZipFile(archive_path, "w") as archive:
        archive.write(result_path, "attempt/result.json")
        archive.write(source_path, "attempt/submission.txt")
    origin = Origin(
        child_attempt_id="new",
        parent_attempt_id="old",
        result_path=result_path,
        result_sha256=hashlib.sha256(result_path.read_bytes()).hexdigest(),
        archive_path=archive_path,
        archive_sha256=hashlib.sha256(archive_path.read_bytes()).hexdigest(),
    )
    assert bind_origin(origin, parent, child, SavedSnapshot()) == (old, new)
    wrong = child.model_copy(update={"attempts": (new.model_copy(update={"repetition": 1}),)})
    with pytest.raises(ValueError, match="exact factor coordinate"):
        bind_origin(origin, parent, wrong, SavedSnapshot())
    source_path.write_text("edited\n")
    with pytest.raises(ValueError, match="archive and local"):
        bind_origin(origin, parent, child, SavedSnapshot())


def test_rejected_native_tool_is_counted_when_runner_accepted_its_feedback(tmp_path: Path) -> None:
    import json

    from langbench.providers.claude_cli import ClaudeCliSession

    envelope = exchange()
    events = envelope["events"]
    assert isinstance(events, list)
    wire = [item for item in events if isinstance(item, dict)]
    wire[1]["message"] = {
        "id": "msg_native_fixture",
        "model": "claude-haiku-5-5",
        "stop_reason": "tool_use",
        "content": [{"type": "tool_use", "name": "ReadFile", "input": {"path": "TASK.md"}}],
    }
    wire[2].update(is_error=True, subtype="error_max_turns", num_turns=1)
    turn = ClaudeCliSession.decode_turn(wire, "claude-haiku-5-5", 1)
    path = tmp_path / "provider.json"
    path.write_text(json.dumps([{**envelope, "exit_code": 1, "events": wire}]))
    accounting = audit_trace(path, "claude-haiku-5-5", (turn,), SavedSnapshot())
    assert accounting.accepted_requests == 1
    assert accounting.known_tokens == 18
    old_diagnostic = audit_trace(path, "claude-haiku-5-5", (), SavedSnapshot())
    assert old_diagnostic.accepted_requests == 0
    assert old_diagnostic.requests == 1


def test_supplemental_grade_requires_all_bindings_and_preserves_old_status(tmp_path: Path) -> None:
    from scripts.haiku_analysis import Origin

    base = {
        "child_attempt_id": "new",
        "parent_attempt_id": "old",
        "result_path": tmp_path / "old/result.json",
        "result_sha256": "a" * 64,
        "archive_path": tmp_path / "old/nexus-evidence.zip",
        "archive_sha256": "b" * 64,
    }
    origin = Origin.model_validate(
        {
            **base,
            "parent_plan_path": tmp_path / "plan.json",
            "parent_plan_sha256": "c" * 64,
            "grade_path": tmp_path / "grade.json",
            "grade_sha256": "d" * 64,
            "source_path": tmp_path / "source.txt",
            "source_sha256": "e" * 64,
        }
    )
    assert origin.parent_plan_sha256 == "c" * 64
    assert origin.grade_path == tmp_path / "grade.json"
    with pytest.raises(ValueError, match="together"):
        Origin.model_validate({**base, "grade_path": tmp_path / "grade.json"})


def test_supplemental_terminal_response_counts_usage_without_accepting_old_turn(
    tmp_path: Path,
) -> None:
    import json

    envelope = exchange()
    path = tmp_path / "provider.json"
    path.write_text(json.dumps([envelope]))
    accounting = audit_trace(path, "claude-haiku-5-5", (), SavedSnapshot(), "supplemental-terminal")
    assert accounting.requests == 1
    assert accounting.accepted_requests == 0
    assert accounting.known_tokens == 18
    with pytest.raises(ValueError, match="accepted turn"):
        audit_trace(path, "claude-haiku-5-5", (), SavedSnapshot())


def test_private_supplement_grades_source_and_keeps_original_provider_error(tmp_path: Path) -> None:
    import hashlib
    import json

    from langbench.catalog.models import ProblemDomain
    from langbench.catalog.store import Catalog
    from langbench.execution.grading import CaseResult, Grade
    from langbench.execution.sandbox import CommandResult
    from langbench.experiments.plan import Attempt, ExperimentConfig, Plan
    from langbench.experiments.runner import AttemptResult
    from scripts.haiku_analysis import Origin, observe

    task = tmp_path / "catalog/cs-fixture"
    variant = task / "variants/python/plain"
    variant.mkdir(parents=True)
    (task / "task.json").write_text(
        json.dumps(
            {
                "id": "cs-fixture",
                "title": "Fixture",
                "domain": "cs",
                "cases": [
                    {
                        "id": "feature",
                        "kind": "feature",
                        "requirement": "new-value",
                        "stdin": "x",
                        "stdout": "1",
                    }
                ],
            }
        )
    )
    (variant / "variant.json").write_text(
        json.dumps(
            {
                "task": "cs-fixture",
                "language": "python",
                "representation": "plain",
                "source": "solution.py",
                "build": "true",
                "run": "python3 runner.py",
            }
        )
    )
    (task / "contract.md").write_text("Return the requested value.\n")
    (variant / "starter").mkdir()
    (variant / "starter/solution.py").write_text("answer = 0\n")
    catalog = Catalog(task.parent)
    config = ExperimentConfig.model_validate(
        {
            "name": "old-error",
            "interaction": "workspace-edit",
            "models": {
                "haiku55": {
                    "provider": "claude-cli",
                    "model": "claude-haiku-5-5",
                    "reasoning_effort": "medium",
                    "claude_cli": {"version": "fixture", "sha256": "a" * 64},
                }
            },
        }
    )
    attempt = Attempt(
        id="old",
        variant="cs-fixture/python/plain",
        model="haiku55",
        repetition=0,
        domain=ProblemDomain.CS,
    )
    plan = Plan(
        config=config,
        image="sha256:fixture",
        catalog_digest="catalog",
        harness_digest="old",
        attempts=(attempt,),
    )
    directory = tmp_path / "attempts/old"
    directory.mkdir(parents=True)
    result = AttemptResult(
        attempt=attempt,
        started_at="2026-11-22T00:00:00Z",
        image=plan.image,
        catalog_digest=plan.catalog_digest,
        harness_digest=plan.harness_digest,
        prompt_digest="prompt",
        source_digest=None,
        status="provider_error",
        error="old-wrapper",
        turns=(),
        tool_calls=0,
        implementation_seconds=1,
        grade=None,
        total_tokens=None,
        cost_usd=None,
    )
    result_path = directory / "result.json"
    result_path.write_text(result.model_dump_json())
    original = result_path.read_bytes()
    (directory / "provider.json").write_text(json.dumps([exchange()]))
    source = tmp_path / "source.txt"
    source.write_text("answer = 0\n")
    command = CommandResult(status="exited", exit_code=0, stdout="", stderr="", seconds=0)
    grade = Grade(
        build=command,
        execution=command.model_copy(update={"stdout": "0\n"}),
        protocol_error=None,
        cases=(
            CaseResult(
                id="feature",
                kind="feature",
                requirement="new-value",
                expected="1",
                actual="0",
                passed=False,
            ),
        ),
    )
    grade_path = tmp_path / "grade.json"
    grade_path.write_text(grade.model_dump_json())
    origin = Origin(
        child_attempt_id="new",
        parent_attempt_id="old",
        result_path=result_path,
        result_sha256=hashlib.sha256(original).hexdigest(),
        archive_path=directory / "nexus-evidence.zip",
        archive_sha256="b" * 64,
        grade_path=grade_path,
        grade_sha256=hashlib.sha256(grade_path.read_bytes()).hexdigest(),
        source_path=source,
        source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
    )
    observed = observe("raw", plan, attempt, directory.parent, catalog, SavedSnapshot(), origin)
    assert observed.status == "provider_error"
    assert observed.graded and observed.source_correct is False
    assert observed.program_outcome == "wrong_answer"
    assert observed.source_sha256 == origin.source_sha256
    assert observed.supplemental_grade_sha256 == origin.grade_sha256
    assert observed.accounting.requests == 1 and observed.accounting.accepted_requests == 0
    assert result_path.read_bytes() == original
    source.write_text("answer = 1\n")
    forged = origin.model_copy(
        update={"source_sha256": hashlib.sha256(source.read_bytes()).hexdigest()}
    )
    with pytest.raises(ValueError, match="replayed source"):
        observe("raw", plan, attempt, directory.parent, catalog, SavedSnapshot(), forged)


def test_output_limit_supplement_counts_four_messages_and_one_usage_total(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import json

    from langbench.providers.api import Turn
    from langbench.providers.claude_cli import ClaudeCliSession

    envelope = exchange()
    original_events = envelope["events"]
    assert isinstance(original_events, list)
    init = original_events[0]
    result = original_events[-1]
    assert isinstance(result, dict)
    result.update(is_error=True, api_error="max_output_tokens")
    events = (
        [init]
        + [
            {"type": "assistant", "message": {"id": f"msg_{index}", "model": "claude-haiku-5-5"}}
            for index in range(4)
        ]
        + [
            {"type": "assistant", "message": {"id": "synthetic", "model": "<synthetic>"}},
            result,
        ]
    )
    path = tmp_path / "provider.json"
    path.write_text(json.dumps([{**envelope, "events": events}]))

    def decoded(_events: list[dict[str, JsonValue]], model: str, _exit_code: int) -> Turn:
        return Turn(
            text="",
            calls=(),
            usage=None,
            model=model,
            stop="max_output_tokens",
            termination="truncated",
            stop_detail="cli-output-token-limit",
        )

    monkeypatch.setattr(ClaudeCliSession, "decode_turn", staticmethod(decoded))
    accounting = audit_trace(
        path, "claude-haiku-5-5", (), SavedSnapshot(), "supplemental-output-limit"
    )
    assert accounting.requests == 1
    assert accounting.accepted_requests == 0
    assert accounting.reported_model_messages == 4
    assert accounting.known_tokens == 18

    def unrelated_limit(_events: list[dict[str, JsonValue]], model: str, _exit_code: int) -> Turn:
        return decoded(_events, model, _exit_code).model_copy(update={"stop_detail": None})

    monkeypatch.setattr(ClaudeCliSession, "decode_turn", staticmethod(unrelated_limit))
    with pytest.raises(ValueError, match="one bound final"):
        audit_trace(path, "claude-haiku-5-5", (), SavedSnapshot(), "supplemental-output-limit")
