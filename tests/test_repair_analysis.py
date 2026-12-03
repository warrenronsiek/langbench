# @feature reporting
# @spec docs/features/reporting.md
# @boundary Constructed agentic evidence only; no providers, Docker or candidate execution.
import json
import shutil
from pathlib import Path
from typing import Any

import pytest

from langbench.catalog.models import Case, Task, Variant
from langbench.catalog.store import Catalog
from langbench.execution.grading import CaseResult, Grade
from langbench.execution.sandbox import CommandResult
from langbench.experiments.plan import ExperimentConfig, Plan, freeze
from langbench.experiments.runner import AttemptResult
from langbench.providers.api import (
    INSTRUCTIONS,
    SHELL_SCHEMA,
    TOOL_DESCRIPTION,
    Purpose,
    ToolCall,
    Turn,
)
from scripts import repair_analysis

OBS = "OK I 7 F 50 T 1 I 2 H 1 0 P C 1 I 9 K 1 W 1 A 0"
IR = "IR 2 1 80 0 1 -1 -1 0 0 2 1 7 30 0"


def write_json(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value))


def write_grade_result(path: Path, value: Any) -> None:
    value["grade"]["execution"]["stdout"] = (
        "\n".join(case["actual"] for case in value["grade"]["cases"] if case["actual"] is not None)
        + "\n"
    )
    write_json(path, value)


def trace(model: str, output: str) -> list[dict[str, Any]]:
    return [
        {
            "thread_start": {
                "model": model,
                "serviceTier": "default",
                "cwd": "/tmp/langbench-codex-synthetic",
                "ephemeral": True,
                "approvalPolicy": "never",
                "sandbox": "read-only",
                "environments": [],
                "runtimeWorkspaceRoots": [],
                "selectedCapabilityRoots": [],
                "allowProviderModelFallback": False,
                "baseInstructions": INSTRUCTIONS[Purpose.IMPLEMENT],
                "developerInstructions": "",
                "dynamicTools": [
                    {
                        "type": "function",
                        "name": "langbench_shell",
                        "description": TOOL_DESCRIPTION,
                        "inputSchema": SHELL_SCHEMA,
                    }
                ],
            }
        },
        {
            "preflight": {
                "auth_type": "chatgpt",
                "callable_mcp_tools": 0,
                "enabled_skills": 0,
                "instruction_sources": 0,
                "model": model,
            }
        },
        {
            "request": {
                "id": 1,
                "method": "turn/start",
                "params": {
                    "threadId": "synthetic",
                    "input": [{"type": "text", "text": repair_analysis.INITIAL_PROMPT}],
                    "environments": [],
                    "runtimeWorkspaceRoots": [],
                    "model": model,
                    "serviceTier": "default",
                    "effort": "medium",
                },
            }
        },
        {
            "event": {
                "id": 10,
                "method": "item/tool/call",
                "params": {
                    "callId": "call",
                    "tool": "langbench_shell",
                    "arguments": {"command": "synthetic", "stdin": ""},
                },
            }
        },
        {
            "request": {
                "id": 10,
                "result": {
                    "contentItems": [{"type": "inputText", "text": output}],
                    "success": True,
                },
            }
        },
        {"event": {"method": "turn/completed", "params": {"turn": {"status": "completed"}}}},
    ]


@pytest.fixture(scope="module")
def population(tmp_path_factory: pytest.TempPathFactory) -> tuple[Plan, Catalog, Path]:
    base = tmp_path_factory.mktemp("repair-population")
    catalog_root = base / "catalog"
    outputs = {
        "0": "OK U F 0 T 0 H 0",
        "1": IR + " RUN OK U F 0 T 0 H 0",
        "2": OBS,
        "3": IR + " RUN " + OBS,
        "4": IR + " RUN " + OBS,
        "5": IR + " RUN1 " + OBS + " RUN2 " + OBS,
    }
    for name in repair_analysis.TASK_TIERS:
        family = catalog_root / name
        family.mkdir(parents=True)
        cases = tuple(
            Case(
                id=f"hidden-{i:03}",
                kind="regression" if i % 6 < 2 else "feature",
                requirement="synthetic saved check",
                stdin=str(i % 6) + " synthetic " + str(i),
                stdout=outputs[str(i % 6)],
            )
            for i in range(312)
        )
        examples = tuple(
            Case(
                id=f"public-{i}",
                kind="feature",
                requirement="synthetic public",
                stdin=str(i % 6) + " public " + str(i),
                stdout=outputs[str(i % 6)],
            )
            for i in range(8)
        )
        task = Task(id=name, title="Synthetic repair", cases=cases, examples=examples)
        (family / "task.json").write_text(task.model_dump_json())
        (family / "contract.md").write_text("Synthetic evidence; never execute.")
        for language, extension in {
            "python": "py",
            "javascript": "mjs",
            "rust": "rs",
            "c": "h",
        }.items():
            variant = Variant.model_validate(
                dict(
                    task=name,
                    language=language,
                    naming="descriptive",
                    source="solution." + extension,
                    build="",
                    run="fake",
                )
            )
            directory = family / "variants" / language / "descriptive"
            (directory / "starter").mkdir(parents=True)
            (directory / "variant.json").write_text(variant.model_dump_json())
            (directory / "starter" / variant.source).write_text("synthetic starter\n")
    catalog = Catalog(catalog_root)
    config = ExperimentConfig.model_validate(
        dict(
            name="synthetic-repair",
            interaction="agentic-shell",
            repetitions=2,
            parallelism=4,
            models={
                label: dict(
                    provider="codex",
                    model=model,
                    reasoning_effort="medium",
                    codex=dict(
                        version="codex-cli 0.162.1",
                        sha256="74c6a6d263f40d65f99c27a815275f5b4ed0bcc2baecc396b4cf3255498bdfc0",
                    ),
                )
                for label, model in (("terra", "gpt-6.1-terra"), ("luna", "gpt-6-luna"))
            },
            budget=dict(
                max_turns=60,
                max_seconds=1200,
                max_reported_tokens=720000,
                max_output_tokens="provider-default",
                tool_seconds=90,
                runtime_output_bytes=1048576,
                program_seconds=30,
            ),
        )
    )
    plan = freeze(config, catalog, repair_analysis.IMAGE)
    attempts = base / "attempts"
    command = CommandResult(status="exited", exit_code=0, stdout="", stderr="", seconds=0)
    for attempt in plan.attempts:
        directory = attempts / attempt.id
        directory.mkdir(parents=True)
        model = config.models[attempt.model].model
        turns = (
            Turn(
                text="",
                calls=(ToolCall(id="call", name="shell", command="synthetic"),),
                usage=None,
                model=model,
                stop="tool_use",
                termination="tool_use",
                cumulative_tokens=100,
            ),
            Turn(
                text="Done",
                calls=(),
                usage=None,
                model=model,
                stop="completed",
                termination="complete",
                cumulative_tokens=100,
            ),
        )
        success = attempt.model == "terra" and attempt.repetition == 0
        hidden_results = tuple(
            CaseResult(
                id=c.id,
                kind=c.kind,
                requirement=c.requirement,
                expected=c.stdout,
                actual=c.stdout
                if success or c.id != "hidden-002"
                else c.stdout.replace("I 7", "I 8"),
                passed=success or c.id != "hidden-002",
            )
            for c in catalog.task(attempt.variant.split("/")[0]).cases
        )
        execution = command.model_copy(
            update={"stdout": "\n".join(c.actual or "" for c in hidden_results) + "\n"}
        )
        grade = Grade(build=command, execution=execution, cases=hidden_results, protocol_error=None)
        source = b"synthetic changed source\n"
        result = AttemptResult(
            attempt=attempt,
            started_at="2026-11-01T00:00:00Z",
            image=plan.image,
            catalog_digest=plan.catalog_digest,
            harness_digest=plan.harness_digest,
            prompt_digest=repair_analysis.sha256(repair_analysis.INITIAL_PROMPT.encode()),
            source_digest=repair_analysis.sha256(source),
            status="completed",
            error=None,
            turns=turns,
            tool_calls=1,
            implementation_seconds=1,
            grade=grade,
            known_tokens=100,
            total_tokens=None,
            cost_usd=None,
        )
        (directory / "result.json").write_text(result.model_dump_json())
        (directory / "submission.txt").write_bytes(source)
        (directory / "prompt.txt").write_text(repair_analysis.INITIAL_PROMPT)
        write_json(directory / "turns.json", [turn.model_dump(mode="json") for turn in turns])
        write_json(
            directory / "tools.json",
            [dict(id="call", command="synthetic", output=command.model_dump_json())],
        )
        write_json(directory / "provider.json", trace(model, command.model_dump_json()))
    return plan, catalog, attempts


@pytest.fixture
def saved(population: tuple[Plan, Catalog, Path], tmp_path: Path) -> tuple[Plan, Catalog, Path]:
    plan, catalog, attempts = population
    shutil.copytree(attempts, tmp_path / "attempts")
    return plan, catalog, tmp_path / "attempts"


def analyze(saved: tuple[Plan, Catalog, Path]) -> dict[str, Any]:
    plan, catalog, attempts = saved
    return repair_analysis.analyze(plan, attempts, catalog)


def change_result(
    saved: tuple[Plan, Catalog, Path], attempt_id: str
) -> tuple[Path, dict[str, Any]]:
    path = saved[2] / attempt_id / "result.json"
    return path, json.loads(path.read_bytes())


def test_complete96_uses_pooled_primary_cells_and_retains_all_tasks_tiers_modes(
    saved: tuple[Plan, Catalog, Path],
) -> None:
    report = analyze(saved)
    assert report["decision"] == "admit" and not report["artifact_issues"]
    assert report["population"]["scheduled"] == report["population"]["graded"] == 96
    assert (
        report["population"]["exact_successes"]
        == report["population"]["behavioral_successes"]
        == 24
    )
    assert report["population"]["known_tokens_lower_bound"] == 9600
    assert report["population"]["program_outcomes"]["wrong_answer"] == 72
    assert report["population"]["complete_token_total"] is None
    assert report["population"]["allocated_subscription_usd"] is None
    assert len(report["model_language_task"]) == 48 and len(report["model_language_tier"]) == 24
    assert len(report["common_interior_terra_tiers"]) == 3
    assert set(report["observations"][0]["per_mode"]) == set("012345")
    assert report["luna_diagnostic_floors"] == [
        "luna/c",
        "luna/javascript",
        "luna/python",
        "luna/rust",
    ]


@pytest.mark.parametrize(
    "damage",
    ["missing", "source", "served", "requested", "capability", "tools", "grade", "foreign"],
)
def test_integrity_and_missing_evidence_cannot_be_counted_as_semantic_hardness(
    saved: tuple[Plan, Catalog, Path], damage: str
) -> None:
    plan, _, attempts = saved
    attempt = plan.attempts[0]
    directory = attempts / attempt.id
    if damage == "missing":
        (directory / "result.json").unlink()
    elif damage == "source":
        (directory / "submission.txt").write_text("tampered")
    elif damage in {"requested", "capability"}:
        value = json.loads((directory / "provider.json").read_bytes())
        if damage == "requested":
            value[2]["request"]["params"]["model"] = "gpt-6.1-sol"
        else:
            value[0]["thread_start"]["environments"] = ["host"]
        write_json(directory / "provider.json", value)
    elif damage == "served":
        path, value = change_result(saved, attempt.id)
        value["turns"][0]["model"] = "gpt-6.1-sol"
        write_json(path, value)
    elif damage == "tools":
        value = json.loads((directory / "tools.json").read_bytes())
        value[0]["command"] = "tampered"
        write_json(directory / "tools.json", value)
    elif damage == "grade":
        path, value = change_result(saved, attempt.id)
        value["grade"]["cases"].pop()
        write_json(path, value)
    else:
        (attempts / "foreign").mkdir()
        shutil.copyfile(directory / "result.json", attempts / "foreign/result.json")
    report = analyze(saved)
    assert report["decision"] == "do-not-admit"
    assert report["population"]["scheduled"] == 96 and report["artifact_issues"]


def test_nonsemantic_grade_is_retained_but_vetoes_admission(
    saved: tuple[Plan, Catalog, Path],
) -> None:
    path, value = change_result(saved, saved[0].attempts[0].id)
    value["status"] = "provider_error"
    write_json(path, value)
    report = analyze(saved)
    assert report["population"]["recorded"] == report["population"]["graded"] == 96
    assert report["population"]["outcomes"]["provider_error"] == 1
    assert not report["gates"]["zero_nonsemantic_outcomes"]["passed"]


def test_unchanged_starter_failures_do_not_supply_state_effect_witness(
    saved: tuple[Plan, Catalog, Path],
) -> None:
    for attempt in saved[0].attempts:
        if attempt.model != "terra" or attempt.repetition != 1:
            continue
        path, value = change_result(saved, attempt.id)
        source = b"synthetic starter\n"
        (path.parent / "submission.txt").write_bytes(source)
        value["source_digest"] = repair_analysis.sha256(source)
        write_json(path, value)
    report = analyze(saved)
    assert not report["gates"]["primary_changed_state_effect_witness"]["passed"]
    assert report["population"]["unchanged_starters"] == 24
    assert report["decision"] == "do-not-admit"


@pytest.mark.parametrize("replacement", ["fuel", "metadata", "ir", "fuel-termination", "identity"])
def test_non_state_effect_discrepancies_do_not_supply_primary_witness(
    saved: tuple[Plan, Catalog, Path], replacement: str
) -> None:
    for attempt in saved[0].attempts:
        if attempt.model != "terra" or attempt.repetition != 1:
            continue
        path, value = change_result(saved, attempt.id)
        case = value["grade"]["cases"][2]
        if replacement == "fuel":
            case["actual"] = OBS.replace("F 50", "F 49")
        elif replacement == "metadata":
            case["actual"] = OBS.replace("K 1", "K 2")
        elif replacement == "fuel-termination":
            case["actual"] = "ERROR FUEL F 0 T 1 I 2 H 1 0 P C 1 I 9 K 1 W 1 A 0"
        elif replacement == "identity":
            case["actual"] = OBS.replace("C 1", "C 2")
        else:
            case["actual"] = case["expected"]
            case["passed"] = True
            case = value["grade"]["cases"][3]
            case["actual"] = case["expected"].replace("IR 2", "IR 3")
            case["passed"] = False
        write_grade_result(path, value)
    report = analyze(saved)
    assert not report["gates"]["primary_changed_state_effect_witness"]["passed"]
    assert report["decision"] == "do-not-admit"


def test_language_pooled_ceiling_and_floor_veto_and_secondary_tier_is_not_a_gate() -> None:
    cells = {
        f"{model}/{language}": dict(
            scheduled=12,
            graded=12,
            exact_successes=6,
            behavioral_successes=6,
            changed_state_effect_mismatch_attempts=1,
        )
        for model in ("terra", "luna")
        for language in ("python", "javascript", "rust", "c")
    }
    assert all(gate["passed"] for gate in repair_analysis.difficulty_gates(cells).values())
    cells["terra/python"]["exact_successes"] = 12
    assert not repair_analysis.difficulty_gates(cells)["primary_pooled_exact_interior"]["passed"]
    cells["terra/python"]["exact_successes"] = 0
    assert not repair_analysis.difficulty_gates(cells)["primary_pooled_exact_interior"]["passed"]
    cells["terra/python"]["exact_successes"] = 6
    cells["luna/c"]["exact_successes"] = cells["luna/c"]["behavioral_successes"] = 0
    assert all(gate["passed"] for gate in repair_analysis.difficulty_gates(cells).values())
    cells["luna/c"]["behavioral_successes"] = 12
    assert not repair_analysis.difficulty_gates(cells)["diagnostic_no_pooled_ceiling"]["passed"]
    assert not any("tier" in key for key in repair_analysis.difficulty_gates(cells))


def test_no_common_interior_tier_is_not_a_primary_veto(saved: tuple[Plan, Catalog, Path]) -> None:
    # Each language sees the same complete mixture. Different tier response shapes
    # remain descriptive, while every pooled Terra cell is6/12.
    patterns = {
        "python": {
            "one-fault": 2,
            "two-faults": 4,
            "three-faults": 0,
        },
        "javascript": {
            "one-fault": 0,
            "two-faults": 2,
            "three-faults": 4,
        },
        "c": {"one-fault": 4, "two-faults": 0, "three-faults": 2},
        "rust": {"one-fault": 4, "two-faults": 0, "three-faults": 2},
    }
    for attempt in saved[0].attempts:
        if attempt.model != "terra":
            continue
        task, language, _ = attempt.variant.split("/")
        count = patterns[language][repair_analysis.TASK_TIERS[task]]
        success = count == 4 or count == 2 and attempt.repetition == 0
        path, value = change_result(saved, attempt.id)
        for case in value["grade"]["cases"]:
            case["actual"] = case["expected"]
            case["passed"] = True
        if not success:
            case = value["grade"]["cases"][2]
            case["actual"] = case["expected"].replace("I 7", "I 8")
            case["passed"] = False
        write_grade_result(path, value)
    report = analyze(saved)
    assert report["decision"] == "admit" and report["common_interior_terra_tiers"] == []


def test_malformed_nested_provider_trace_is_an_explicit_artifact_issue(
    saved: tuple[Plan, Catalog, Path],
) -> None:
    directory = saved[2] / saved[0].attempts[0].id
    value = json.loads((directory / "provider.json").read_bytes())
    value[3]["event"] = None
    write_json(directory / "provider.json", value)
    report = analyze(saved)
    assert report["decision"] == "do-not-admit" and report["artifact_issues"]


def test_correctable_shell_failure_is_not_a_terminal_operational_failure(
    saved: tuple[Plan, Catalog, Path],
) -> None:
    directory = saved[2] / saved[0].attempts[0].id
    value = json.loads((directory / "tools.json").read_bytes())
    output = json.loads(value[0]["output"])
    output["exit_code"] = 2
    value[0]["output"] = json.dumps(output)
    write_json(directory / "tools.json", value)
    provider = json.loads((directory / "provider.json").read_bytes())
    provider[4]["request"]["result"]["contentItems"][0]["text"] = value[0]["output"]
    write_json(directory / "provider.json", provider)
    report = analyze(saved)
    assert report["decision"] == "admit"
    assert report["population"]["tool_outcomes"]["nonzero_exit"] == 1


def test_raw_valid_tool_arguments_cannot_be_relabelled_as_invalid(
    saved: tuple[Plan, Catalog, Path],
) -> None:
    attempt = saved[0].attempts[0]
    directory = saved[2] / attempt.id
    path, result = change_result(saved, attempt.id)
    result["turns"][0]["calls"][0]["error"] = "expected shell(command, stdin)"
    write_json(path, result)
    write_json(directory / "turns.json", result["turns"])
    tools = json.loads((directory / "tools.json").read_bytes())
    tools[0]["output"] = "expected shell(command, stdin)"
    write_json(directory / "tools.json", tools)
    provider = json.loads((directory / "provider.json").read_bytes())
    provider[4]["request"]["result"]["contentItems"][0]["text"] = tools[0]["output"]
    write_json(directory / "provider.json", provider)
    report = analyze(saved)
    assert report["decision"] == "do-not-admit" and report["artifact_issues"]


def test_cli_exclusive_output_preserves_first_saved_analysis(
    saved: tuple[Plan, Catalog, Path], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import sys

    plan, catalog, attempts = saved
    plan_path = tmp_path / "plan.json"
    plan_path.write_text(plan.model_dump_json())
    output = tmp_path / "analysis.json"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "repair_analysis",
            str(plan_path),
            str(attempts),
            "--catalog",
            str(catalog.root),
            "--output",
            str(output),
        ],
    )
    assert repair_analysis.main() == 0
    held = output.read_bytes()
    with pytest.raises(SystemExit) as ended:
        repair_analysis.main()
    assert ended.value.code == 2 and output.read_bytes() == held


@pytest.mark.parametrize(
    "corruption",
    [
        "stdout",
        "invented-case",
        "protocol",
        "known-tokens",
        "total-tokens",
        "cost",
        "known-cost",
        "wire-tokens",
        "missing-execution",
        "build-status",
        "execution-status",
    ],
)
def test_review_corruption_cannot_create_outputs_or_accounting(
    saved: tuple[Plan, Catalog, Path], corruption: str
) -> None:
    plan, catalog, attempts = saved
    attempt = plan.attempts[0]
    directory = attempts / attempt.id
    result = AttemptResult.model_validate_json((directory / "result.json").read_bytes())
    grade = result.grade
    assert grade is not None and grade.execution is not None
    if corruption == "stdout":
        result = result.model_copy(
            update={
                "grade": grade.model_copy(
                    update={"execution": grade.execution.model_copy(update={"stdout": ""})}
                )
            }
        )
    elif corruption == "missing-execution":
        result = result.model_copy(update={"grade": grade.model_copy(update={"execution": None})})
    elif corruption == "build-status":
        result = result.model_copy(
            update={
                "grade": grade.model_copy(
                    update={"build": grade.build.model_copy(update={"status": "timeout"})}
                )
            }
        )
    elif corruption == "execution-status":
        result = result.model_copy(
            update={
                "grade": grade.model_copy(
                    update={"execution": grade.execution.model_copy(update={"status": "timeout"})}
                )
            }
        )
    elif corruption == "invented-case":
        cases = tuple(
            c.model_copy(update={"actual": c.expected.replace("I 7", "I 9"), "passed": False})
            if c.id == "hidden-002"
            else c
            for c in grade.cases
        )
        result = result.model_copy(update={"grade": grade.model_copy(update={"cases": cases})})
    elif corruption == "protocol":
        result = result.model_copy(
            update={"grade": grade.model_copy(update={"protocol_error": "invented"})}
        )
    elif corruption == "known-tokens":
        result = result.model_copy(update={"known_tokens": 999999999999})
    elif corruption == "total-tokens":
        result = result.model_copy(update={"total_tokens": 100})
    elif corruption in {"cost", "known-cost"}:
        from decimal import Decimal

        result = result.model_copy(
            update={("cost_usd" if corruption == "cost" else "known_cost_usd"): Decimal(0)}
        )
    else:
        provider = json.loads((directory / "provider.json").read_bytes())
        provider.insert(
            -1,
            {
                "event": {
                    "method": "thread/tokenUsage/updated",
                    "params": {
                        "tokenUsage": {
                            "total": {
                                "inputTokens": 20,
                                "outputTokens": 10,
                                "totalTokens": 30,
                                "cachedInputTokens": 0,
                                "reasoningOutputTokens": 0,
                            }
                        }
                    },
                }
            },
        )
        write_json(directory / "provider.json", provider)
    with pytest.raises(ValueError):
        repair_analysis.audit_attempt(plan, attempt, directory, catalog, result)


@pytest.mark.parametrize("outcome", ["partial-timeout", "extra-line", "failed-build"])
def test_saved_full_stream_audit_preserves_valid_program_failures(
    saved: tuple[Plan, Catalog, Path], outcome: str
) -> None:
    plan, catalog, attempts = saved
    attempt = plan.attempts[0]
    directory = attempts / attempt.id
    result = AttemptResult.model_validate_json((directory / "result.json").read_bytes())
    assert result.grade is not None and result.grade.execution is not None
    grade = result.grade
    assert grade.execution is not None
    original_execution = grade.execution
    if outcome == "partial-timeout":
        lines = original_execution.stdout.splitlines()[:3]
        execution = original_execution.model_copy(
            update={"stdout": "\n".join(lines), "status": "timeout", "exit_code": None}
        )
        cases = tuple(
            case.model_copy(
                update={
                    "actual": lines[i].strip() if i < 3 else None,
                    "passed": i < 3 and lines[i].strip() == case.expected,
                }
            )
            for i, case in enumerate(grade.cases)
        )
        grade = grade.model_copy(
            update={
                "execution": execution,
                "cases": cases,
                "protocol_error": "expected 312 output lines, received 3",
            }
        )
    elif outcome == "extra-line":
        execution = original_execution.model_copy(
            update={"stdout": original_execution.stdout + "extra\n"}
        )
        grade = grade.model_copy(
            update={
                "execution": execution,
                "protocol_error": "expected 312 output lines, received 313",
            }
        )
    else:
        grade = grade.model_copy(
            update={
                "build": grade.build.model_copy(update={"exit_code": 1}),
                "execution": None,
                "cases": tuple(
                    case.model_copy(update={"actual": None, "passed": False})
                    for case in grade.cases
                ),
                "protocol_error": None,
            }
        )
    checked = repair_analysis.audit_attempt(
        plan, attempt, directory, catalog, result.model_copy(update={"grade": grade})
    )
    assert checked["source_sha256"] == result.source_digest


@pytest.mark.parametrize("corruption", ["normalized-failure", "raw-failure", "earlier-failure"])
def test_terminal_result_label_cannot_hide_provider_failure(
    saved: tuple[Plan, Catalog, Path], corruption: str
) -> None:
    plan, catalog, attempts = saved
    attempt = plan.attempts[0]
    directory = attempts / attempt.id
    result = AttemptResult.model_validate_json((directory / "result.json").read_bytes())
    if corruption != "raw-failure":
        turns = list(result.turns)
        index = -1 if corruption == "normalized-failure" else 0
        turns[index] = turns[index].model_copy(
            update={"termination": "provider_error", "stop": "failed"}
        )
        result = result.model_copy(update={"turns": tuple(turns)})
        write_json(
            directory / "turns.json", [turn.model_dump(mode="json") for turn in result.turns]
        )
    else:
        provider = json.loads((directory / "provider.json").read_bytes())
        provider[-1]["event"]["params"]["turn"]["status"] = "failed"
        write_json(directory / "provider.json", provider)
    with pytest.raises(ValueError):
        repair_analysis.audit_attempt(plan, attempt, directory, catalog, result)


@pytest.mark.parametrize("outcome", ["budget-at-tool-pause", "startup-provider-failure"])
def test_terminal_audit_preserves_budget_pause_and_unavailable_startup(
    saved: tuple[Plan, Catalog, Path], outcome: str
) -> None:
    plan, catalog, attempts = saved
    attempt = plan.attempts[0]
    directory = attempts / attempt.id
    result = AttemptResult.model_validate_json((directory / "result.json").read_bytes())
    provider = json.loads((directory / "provider.json").read_bytes())
    if outcome == "budget-at-tool-pause":
        result = result.model_copy(update={"status": "budget_exhausted", "turns": result.turns[:1]})
        write_json(directory / "provider.json", provider[:4])
    else:
        result = result.model_copy(
            update={
                "status": "provider_error",
                "turns": (),
                "grade": None,
                "source_digest": None,
                "known_tokens": 0,
                "tool_calls": 0,
            }
        )
        write_json(directory / "provider.json", [])
        (directory / "tools.json").unlink()
        (directory / "submission.txt").unlink()
    write_json(directory / "turns.json", [turn.model_dump(mode="json") for turn in result.turns])
    checked = repair_analysis.audit_attempt(plan, attempt, directory, catalog, result)
    assert checked["provider_context_verified"] == (outcome == "budget-at-tool-pause")


def test_malformed_raw_counter_is_a_validation_error_not_an_analysis_crash(
    saved: tuple[Plan, Catalog, Path],
) -> None:
    plan, catalog, attempts = saved
    attempt = plan.attempts[0]
    directory = attempts / attempt.id
    result = AttemptResult.model_validate_json((directory / "result.json").read_bytes())
    provider = json.loads((directory / "provider.json").read_bytes())
    provider.insert(
        -1, {"event": {"method": "thread/tokenUsage/updated", "params": {"tokenUsage": None}}}
    )
    write_json(directory / "provider.json", provider)
    with pytest.raises(ValueError):
        repair_analysis.audit_attempt(plan, attempt, directory, catalog, result)
