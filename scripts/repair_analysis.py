# @feature reporting
# @spec docs/features/reporting.md
# @entrypoint analyze
# @boundary Codex trace dictionaries are saved external JSON; checked at this audit boundary.
"""Audit the fixed V7 repair mixture using saved agentic evidence, without execution."""

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from pydantic import TypeAdapter

from langbench.catalog.models import Case, Record
from langbench.catalog.store import Catalog
from langbench.execution.grading import Grade
from langbench.execution.sandbox import CommandResult
from langbench.experiments.plan import Attempt, Plan, validate_plan
from langbench.experiments.runner import AttemptResult
from langbench.providers.api import (
    INSTRUCTIONS,
    SHELL_SCHEMA,
    TOOL_DESCRIPTION,
    Purpose,
    ShellInput,
    Turn,
)
from langbench.providers.codex import CumulativeUsage
from scripts.control_analysis import control_observation

CALCULATOR_SHA256 = "1b97149a6e8b68ec01f0a784224efc332bab62dc3aa34bda8aec45d7759e2fe2"
IMAGE = "sha256:e9e1bf7231cb9a6d7f38b1b5b34841ab3affb05abfad1c262675ec02f533b754"
CLI_SHA256 = "74c6a6d263f40d65f99c27a815275f5b4ed0bcc2baecc396b4cf3255498bdfc0"
INITIAL_PROMPT = "Implement the change in TASK.md. The complete public module is in /work."
LANGUAGES = {"python", "javascript", "rust", "c"}
MODELS = {"terra", "luna"}
NON_SEMANTIC = {
    "infrastructure_error",
    "provider_error",
    "submission_error",
    "refused",
    "truncated",
}
TASK_TIERS = {
    "snapshot-cell-alias": "one-fault",
    "snapshot-arena-lifetime": "one-fault",
    "wind-activation-identity": "two-faults",
    "restored-transfer-payload": "two-faults",
    "callback-extent-lifetime": "three-faults",
    "captured-transfer-administration": "three-faults",
}


class SavedTool(Record):
    id: str
    command: str
    output: str


def sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def trace_objects(path: Path) -> list[dict[str, Any]]:
    value = json.loads(path.read_bytes())
    require(
        isinstance(value, list) and all(isinstance(row, dict) for row in value),
        "provider trace must be an object array",
    )
    for row in value:
        for key in ("thread_start", "preflight", "request", "event"):
            if key in row:
                require(isinstance(row[key], dict), "malformed nested provider trace object")
        if "event" in row:
            event = row["event"]
            require(isinstance(event.get("params", {}), dict), "malformed event parameters")
            if event.get("method") in {"item/started", "item/completed"}:
                require(
                    isinstance(event.get("params", {}).get("item"), dict),
                    "malformed native capability item",
                )
        if "request" in row and "params" in row["request"]:
            require(isinstance(row["request"]["params"], dict), "malformed request parameters")
    return value  # type: ignore[no-any-return]


def audit_terminal(result: AttemptResult, trace: list[dict[str, Any]]) -> None:
    for turn in result.turns[:-1]:
        require(
            turn.termination == turn.stop == "tool_use" and len(turn.calls) == 1,
            "nonfinal normalized turn is not a tool pause",
        )
    if not result.turns:
        require(result.status != "completed", "completed result has no returned turn")
        return
    last = result.turns[-1]
    if last.calls:
        require(last.termination == last.stop == "tool_use", "tool pause termination differs")
    else:
        require(
            last.termination in {"complete", "refused", "truncated", "provider_error"},
            "normalized final turn is not terminal",
        )
    if result.status == "completed":
        require(
            not last.calls and last.termination == "complete" and last.stop == "completed",
            "completed result hides a normalized provider failure",
        )
    if result.status == "budget_exhausted":
        require(
            bool(last.calls) and last.termination == "tool_use",
            "budget result does not end at a tool pause",
        )
    if last.termination in NON_SEMANTIC:
        require(
            result.status == last.termination, "terminal outcome differs from normalized failure"
        )
    terminal = [
        row["event"]["params"].get("turn")
        for row in trace
        if row.get("event", {}).get("method") == "turn/completed"
    ]
    if last.calls:
        require(not terminal, "raw native completion contradicts final tool pause")
    elif last.termination in {"complete", "provider_error"}:
        require(
            len(terminal) == 1 and isinstance(terminal[0], dict),
            "normalized terminal turn lacks one native completion",
        )
        status = terminal[0].get("status")
        require(
            status == last.stop and (status == "completed") == (last.termination == "complete"),
            "raw native completion differs from normalized termination",
        )


def audit_accounting(result: AttemptResult, trace: list[dict[str, Any]]) -> dict[str, Any]:
    reported = max(
        sum(t.usage.total for t in result.turns if t.usage is not None),
        max((t.cumulative_tokens or 0 for t in result.turns), default=0),
    )
    require(
        result.known_tokens == reported, "known token lower bound differs from normalized usage"
    )
    complete = (
        bool(result.turns)
        and len(trace) == len(result.turns)
        and all(t.usage is not None for t in result.turns)
    )
    expected_total = (
        sum(t.usage.total for t in result.turns if t.usage is not None) if complete else None
    )
    require(
        result.total_tokens == expected_total, "complete token availability differs from runner"
    )
    require(
        result.cost_usd is None and result.known_cost_usd is None,
        "Codex subscription USD accounting must remain unavailable",
    )
    index = -1
    latest = None
    verified = 0

    def check_group() -> None:
        nonlocal verified
        if latest is not None and 0 <= index < len(result.turns):
            turn = result.turns[index]
            require(
                turn.cumulative_tokens == latest.total,
                "raw token counter differs from normalized returned turn",
            )
            if turn.usage is not None:
                require(turn.usage == latest, "raw usage differs from normalized usage")
            verified += 1

    for row in trace:
        if "request" in row:
            check_group()
            index += 1
        elif row.get("event", {}).get("method") == "thread/tokenUsage/updated":
            update = row["event"]["params"].get("tokenUsage")
            require(isinstance(update, dict), "malformed raw token usage object")
            latest = CumulativeUsage.model_validate(update.get("total")).usage()
    check_group()
    return {
        "raw_token_counter_bound_groups": verified,
        "token_accounting_provenance": "Exact frozen-runner lower-bound/availability formula "
        "over normalized turns; raw cumulative counters/usage are additionally bound when "
        "present in returned request groups. Missing raw counters are not invented; failed "
        "unreturned request suffixes do not create normalized usage or complete accounting.",
    }


def audit_command(command: CommandResult) -> None:
    require(
        (command.status == "exited") == (command.exit_code is not None),
        "saved command status/exit-code contradicts Docker result protocol",
    )


def audit_saved_grade(grade: Grade, cases: tuple[Case, ...]) -> None:
    audit_command(grade.build)
    if grade.build.exit_code == 0:
        require(grade.execution is not None, "successful build lacks saved execution")
        assert grade.execution is not None
        audit_command(grade.execution)
        lines = grade.execution.stdout.splitlines()
        protocol = (
            f"expected {len(cases)} output lines, received {len(lines)}"
            if len(lines) != len(cases)
            else None
        )
    else:
        require(grade.execution is None, "failed build has invented execution")
        lines = []
        protocol = None
    require(grade.protocol_error == protocol, "saved output line-count protocol differs")
    require(
        [(c.id, c.kind, c.requirement, c.expected) for c in grade.cases]
        == [(c.id, c.kind, c.requirement, c.stdout) for c in cases],
        "Grade differs from entire frozen case population",
    )
    for index, case in enumerate(grade.cases):
        actual = lines[index].strip() if index < len(lines) else None
        require(
            case.actual == actual and case.passed == (actual == case.expected),
            "saved case output/verdict differs from original execution stdout",
        )


def audit_provider(
    plan: Plan,
    attempt: Attempt,
    directory: Path,
    result: AttemptResult,
    tools: tuple[SavedTool, ...],
) -> dict[str, Any]:
    trace = trace_objects(directory / "provider.json")
    audit_terminal(result, trace)
    accounting = audit_accounting(result, trace)
    config = plan.config.models[attempt.model]
    require(
        all(turn.model == config.model for turn in result.turns), "served model differs from plan"
    )
    calls = [call for turn in result.turns for call in turn.calls]
    require(all(len(turn.calls) <= 1 for turn in result.turns), "unexpected multiple native calls")
    require(all(call.name == "shell" for call in calls), "non-shell normalized tool")
    require(len({call.id for call in calls}) == len(calls), "duplicate normalized call identities")
    require(result.tool_calls == len(tools) <= len(calls), "executed tool inventory differs")
    require(
        len(tools) == len(calls) or result.status == "budget_exhausted",
        "unexecuted tool calls without a declared budget stop",
    )
    outcomes: Counter[str] = Counter()
    for call, tool in zip(calls, tools, strict=False):
        require((call.id, call.command) == (tool.id, tool.command), "saved tool differs from call")
        if call.error is not None:
            require(tool.output == call.error, "invalid-tool feedback differs")
            outcomes["invalid_arguments"] += 1
        else:
            command = CommandResult.model_validate_json(tool.output)
            audit_command(command)
            outcomes[
                command.status
                if command.status != "exited"
                else "exit0"
                if command.exit_code == 0
                else "nonzero_exit"
            ] += 1
    starts = [row["thread_start"] for row in trace if "thread_start" in row]
    preflights = [row["preflight"] for row in trace if "preflight" in row]
    requests = [row["request"] for row in trace if "request" in row]
    events = [row["event"] for row in trace if "event" in row]
    if not trace and not result.turns:
        return {
            **accounting,
            "provider_context_verified": False,
            "provider_requests": 0,
            "tool_outcomes": dict(outcomes),
            "requested_tools": 0,
            "executed_tools": len(tools),
        }
    require(len(starts) == 1, "missing or repeated thread declaration")
    expected = {
        "model": config.model,
        "serviceTier": "default",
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
    require(
        isinstance(starts[0], dict) and all(starts[0].get(k) == v for k, v in expected.items()),
        "thread model/context/tool isolation differs",
    )
    expected_preflight = {
        "auth_type": "chatgpt",
        "callable_mcp_tools": 0,
        "enabled_skills": 0,
        "instruction_sources": 0,
        "model": config.model,
    }
    if not result.turns and not preflights and result.status in NON_SEMANTIC:
        return {
            **accounting,
            "provider_context_verified": False,
            "provider_requests": len(requests),
            "tool_outcomes": dict(outcomes),
            "requested_tools": 0,
            "executed_tools": len(tools),
        }
    require(
        preflights == [expected_preflight], "missing or inconsistent served-model/isolation proof"
    )
    require(
        len(requests) == len(result.turns)
        or result.status == "provider_error"
        and len(requests) == len(result.turns) + 1,
        "provider request inventory differs from returned/failed turns",
    )
    dynamic = [event for event in events if event.get("method") == "item/tool/call"]
    require(
        len(dynamic) == len(calls)
        or result.status == "provider_error"
        and len(dynamic) == len(calls) + 1,
        "raw dynamic calls differ from normalized turns",
    )
    for event, call in zip(dynamic, calls, strict=False):
        raw = event["params"]
        require(
            raw.get("tool") == "langbench_shell" and raw.get("callId") == call.id,
            "raw tool name/identity differs",
        )
        if call.error is None:
            arguments = ShellInput.model_validate(raw.get("arguments"))
            require(
                (arguments.command, arguments.stdin) == (call.command, call.stdin),
                "raw shell arguments differ from normalized call",
            )
        else:
            try:
                ShellInput.model_validate(raw.get("arguments"))
            except ValueError:
                require(
                    call.error == "expected shell(command, stdin)"
                    and call.command == call.stdin == "",
                    "invalid tool arguments have inconsistent normalized feedback",
                )
            else:
                raise ValueError("valid raw tool arguments relabelled as invalid")
    for index, request in enumerate(requests):
        if index == 0:
            parameters = request.get("params", {})
            require(
                request.get("method") == "turn/start"
                and parameters.get("input") == [{"type": "text", "text": INITIAL_PROMPT}]
                and parameters.get("model") == config.model
                and parameters.get("effort") == "medium"
                and parameters.get("serviceTier") == "default"
                and parameters.get("environments") == parameters.get("runtimeWorkspaceRoots") == []
                and "outputSchema" not in parameters,
                "initial request/context/model differs",
            )
        else:
            require(
                index - 1 < len(tools) and index - 1 < len(dynamic),
                "provider received an unrecorded tool response",
            )
            expected_response = {
                "contentItems": [{"type": "inputText", "text": tools[index - 1].output}],
                "success": True,
            }
            require(
                request.get("id") == dynamic[index - 1].get("id")
                and request.get("result") == expected_response
                and "method" not in request,
                "forwarded tool result differs from saved Docker result",
            )
    for event in events:
        require(event.get("method") != "model/rerouted", "provider rerouted requested model")
        if event.get("method") in {"item/started", "item/completed"}:
            require(
                event.get("params", {}).get("item", {}).get("type")
                in {
                    "userMessage",
                    "agentMessage",
                    "reasoning",
                    "dynamicToolCall",
                    "contextCompaction",
                    "functionCallOutput",
                    "plan",
                },
                "unexpected native capability event",
            )
    return {
        **accounting,
        "provider_context_verified": True,
        "provider_requests": len(requests),
        "tool_outcomes": dict(outcomes),
        "requested_tools": len(calls),
        "executed_tools": len(tools),
    }


def audit_attempt(
    plan: Plan, attempt: Attempt, directory: Path, catalog: Catalog, result: AttemptResult
) -> dict[str, Any]:
    require(
        result.attempt == attempt
        and (result.image, result.catalog_digest, result.harness_digest)
        == (plan.image, plan.catalog_digest, plan.harness_digest),
        "frozen attempt identity differs",
    )
    require(len(result.turns) <= plan.config.budget.max_turns, "attempt exceeds frozen turn budget")
    prompt = directory / "prompt.txt"
    if not prompt.exists():
        require(
            not result.turns
            and result.grade is None
            and result.source_digest is None
            and result.status in NON_SEMANTIC,
            "missing initial context after interaction",
        )
        require(
            result.tool_calls == 0 and trace_objects(directory / "provider.json") == [],
            "startup failure has unbound provider/tool evidence",
        )
        accounting = audit_accounting(result, [])
        return {
            **accounting,
            "initial_context_available": False,
            "changed_source": False,
            "provider_context_verified": False,
            "tool_outcomes": {},
        }
    require(
        prompt.read_bytes() == INITIAL_PROMPT.encode()
        and sha256(prompt.read_bytes()) == result.prompt_digest,
        "initial fixed prompt differs",
    )
    turns_path = directory / "turns.json"
    if turns_path.is_file():
        require(
            TypeAdapter(tuple[Turn, ...]).validate_json(turns_path.read_bytes()) == result.turns,
            "normalized turn transcript differs from result",
        )
    else:
        require(not result.turns, "returned turns lack saved normalized transcript")
    tools_path = directory / "tools.json"
    tools = (
        TypeAdapter(tuple[SavedTool, ...]).validate_json(tools_path.read_bytes())
        if tools_path.is_file()
        else ()
    )
    provider = audit_provider(plan, attempt, directory, result, tools)
    variant = catalog.variant(attempt.variant)
    source = directory / "submission.txt"
    starter = (
        catalog.root
        / variant.task
        / "variants"
        / variant.language
        / variant.naming
        / "starter"
        / variant.source
    )
    source_hash = None
    changed = False
    if source.exists() or result.grade is not None or result.source_digest is not None:
        content = source.read_bytes()
        content.decode("utf-8")
        require(
            len(content) <= 262144 and sha256(content) == result.source_digest,
            "final source bytes/digest differ",
        )
        source_hash = sha256(content)
        changed = content != starter.read_bytes()
    if result.grade is not None:
        task = catalog.task(variant.task)
        audit_saved_grade(result.grade, task.cases)
    return {
        **provider,
        "initial_context_available": True,
        "normalized_turns_available": turns_path.is_file(),
        "source_sha256": source_hash,
        "starter_sha256": sha256(starter.read_bytes()),
        "changed_source": changed,
        "implementation_seconds": result.implementation_seconds,
    }


def program_outcome(grade: Grade) -> str:
    if grade.build.status != "exited" or grade.build.exit_code != 0:
        return "build_failure"
    if (
        grade.execution is None
        or grade.execution.status != "exited"
        or grade.execution.exit_code != 0
    ):
        return "execution_failure"
    if grade.protocol_error is not None:
        return "output_protocol_failure"
    return "exact_success" if grade.success else "wrong_answer"


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    tools: Counter[str] = Counter()
    for row in rows:
        tools.update(row.get("tool_outcomes", {}))
    return {
        "scheduled": len(rows),
        "recorded": sum(r["recorded"] for r in rows),
        "graded": sum(r["graded"] for r in rows),
        "integrity_validated_graded": sum(r["graded"] and not r["artifact_issues"] for r in rows),
        "exact_successes": sum(r["success"] for r in rows),
        "behavioral_successes": sum(r.get("behavioral_success", False) for r in rows),
        "changed_state_effect_mismatch_attempts": sum(
            r.get("changed_state_effect_witness", False) for r in rows
        ),
        "state_effect_mismatch_attempts": sum(
            r.get("state_effect_mismatches", 0) > 0 for r in rows
        ),
        "unchanged_starters": sum(
            r.get("source_sha256") is not None and not r.get("changed_source") for r in rows
        ),
        "outcomes": dict(sorted(Counter(r["status"] for r in rows).items())),
        "program_outcomes": dict(
            sorted(Counter(r.get("program_outcome", "unavailable") for r in rows).items())
        ),
        "tool_outcomes": dict(sorted(tools.items())),
        "executed_tool_calls": sum(r.get("executed_tools", 0) for r in rows),
        "known_tokens_lower_bound": sum(r["known_tokens"] or 0 for r in rows),
        "unavailable_known_token_subtotals": sum(r["known_tokens"] is None for r in rows),
        "complete_token_accounting_attempts": sum(r["total_tokens"] is not None for r in rows),
        "complete_token_total": (
            sum(r["total_tokens"] for r in rows)
            if rows and all(r["total_tokens"] is not None for r in rows)
            else None
        ),
        "allocated_subscription_usd": None,
    }


def difficulty_gates(cells: dict[str, Any]) -> dict[str, Any]:
    complete = set(cells) == {f"{m}/{lang}" for m in MODELS for lang in LANGUAGES} and all(
        row["scheduled"] == row["graded"] == 12 for row in cells.values()
    )
    primary = [row for key, row in cells.items() if key.startswith("terra/")]
    diagnostic = [row for key, row in cells.items() if key.startswith("luna/")]
    return {
        "primary_pooled_exact_interior": {
            "passed": complete and all(1 <= r["exact_successes"] <= 11 for r in primary)
        },
        "primary_pooled_behavioral_interior": {
            "passed": complete and all(1 <= r["behavioral_successes"] <= 11 for r in primary)
        },
        "primary_changed_state_effect_witness": {
            "passed": complete
            and all(r["changed_state_effect_mismatch_attempts"] >= 1 for r in primary)
        },
        "diagnostic_no_pooled_ceiling": {
            "passed": complete
            and all(
                r["exact_successes"] < 12 and r["behavioral_successes"] < 12 for r in diagnostic
            )
        },
    }


def analyze(plan: Plan, directory: Path, catalog: Catalog) -> dict[str, Any]:
    pinned = Path(__file__).with_name("control_analysis.py")
    require(
        sha256(pinned.read_bytes()) == CALCULATOR_SHA256, "shared pure classifier source drifted"
    )
    issues = []
    try:
        validate_plan(plan, catalog)
    except ValueError as failure:
        issues.append(str(failure))
    expected_ids = {a.id for a in plan.attempts}
    if len(expected_ids) != len(plan.attempts):
        issues.append("duplicate scheduled attempt identities")
    issues += [
        f"foreign result directory: {p.parent.name}"
        for p in sorted(directory.glob("*/result.json"))
        if p.parent.name not in expected_ids
    ]
    rows: list[dict[str, Any]] = []
    for attempt in plan.attempts:
        task, language, naming = attempt.variant.split("/")
        row: dict[str, Any] = {
            "attempt_id": attempt.id,
            "model": attempt.model,
            "task": task,
            "language": language,
            "naming": naming,
            "tier": TASK_TIERS.get(task, "unrecognized"),
            "recorded": False,
            "graded": False,
            "status": "missing",
            "success": False,
            "known_tokens": None,
            "total_tokens": None,
            "artifact_issues": [],
        }
        path = directory / attempt.id / "result.json"
        if not path.is_file():
            row["artifact_issues"].append("missing result")
        else:
            row["recorded"] = True
            try:
                result = AttemptResult.model_validate_json(path.read_bytes())
                row.update(
                    status=result.status,
                    graded=result.grade is not None,
                    known_tokens=result.known_tokens,
                    total_tokens=result.total_tokens,
                    error=result.error,
                    tool_calls=result.tool_calls,
                )
                row.update(audit_attempt(plan, attempt, path.parent, catalog, result))
                if result.grade is not None:
                    row.update(
                        program_outcome=program_outcome(result.grade),
                        build_status=result.grade.build.status,
                        build_exit_code=result.grade.build.exit_code,
                        execution_status=result.grade.execution.status
                        if result.grade.execution
                        else None,
                        execution_exit_code=result.grade.execution.exit_code
                        if result.grade.execution
                        else None,
                        output_protocol_error=result.grade.protocol_error,
                    )
                    modes = {c.id: c.stdin.split()[0] for c in catalog.task(task).cases}
                    row.update(control_observation(result.grade, modes))
                    row["success"] = result.grade.success
                    row["changed_state_effect_witness"] = (
                        row["changed_source"] and row["state_effect_mismatches"] > 0
                    )
            except (ValueError, KeyError, IndexError, OSError, UnicodeError) as failure:
                row["artifact_issues"].append(
                    str(failure) if type(failure) is ValueError else type(failure).__name__
                )
        issues += [f"{attempt.id}: {failure}" for failure in row["artifact_issues"]]
        rows.append(row)
    grouped: dict[str, dict[str, list[dict[str, Any]]]] = {
        kind: defaultdict(list)
        for kind in ("model_language", "model_language_task", "model_language_tier")
    }
    for row in rows:
        base = row["model"] + "/" + row["language"]
        grouped["model_language"][base].append(row)
        grouped["model_language_task"][base + "/" + row["task"]].append(row)
        grouped["model_language_tier"][base + "/" + row["tier"]].append(row)
    summaries = {
        kind: {key: summarize(group) for key, group in sorted(values.items())}
        for kind, values in grouped.items()
    }
    cells = summaries["model_language"]
    common = [
        tier
        for tier in sorted(set(TASK_TIERS.values()))
        if all(
            (cell := summaries["model_language_tier"].get("terra/" + language + "/" + tier))
            is not None
            and cell["scheduled"] == cell["graded"] == 4
            and 1 <= cell["exact_successes"] <= 3
            and 1 <= cell["behavioral_successes"] <= 3
            and cell["changed_state_effect_mismatch_attempts"] >= 1
            for language in LANGUAGES
        )
    ]
    budget = plan.config.budget
    actual = Counter((a.variant, a.model, a.repetition) for a in plan.attempts)
    expected = {
        (f"{task}/{lang}/descriptive", model, repetition)
        for task in TASK_TIERS
        for lang in LANGUAGES
        for model in MODELS
        for repetition in range(2)
    }
    model_pins = {
        label: (
            m.provider,
            m.model,
            m.reasoning_effort,
            m.codex.version if m.codex else None,
            m.codex.sha256 if m.codex else None,
        )
        for label, m in plan.config.models.items()
    }
    design = (
        set(actual) == expected
        and set(actual.values()) == {1}
        and plan.image == IMAGE
        and plan.config.interaction == "agentic-shell"
        and plan.config.repetitions == 2
        and plan.config.parallelism == 4
        and (
            budget.max_turns,
            budget.max_seconds,
            budget.max_reported_tokens,
            budget.max_output_tokens,
            budget.tool_seconds,
            budget.runtime_output_bytes,
            budget.program_seconds,
        )
        == (60, 1200, 720000, "provider-default", 90, 1048576, 30)
        and model_pins
        == {
            "terra": ("codex", "gpt-6.1-terra", "medium", "codex-cli 0.162.1", CLI_SHA256),
            "luna": ("codex", "gpt-6-luna", "medium", "codex-cli 0.162.1", CLI_SHA256),
        }
        and all(
            len(catalog.task(task).cases) == 312
            and len(catalog.task(task).examples) == 8
            and {c.stdin.split()[0] for c in catalog.task(task).cases} == set("012345")
            for task in TASK_TIERS
        )
    )
    population = summarize(rows)
    gates = {
        "frozen_design": {"passed": design},
        "complete_96_observations": {
            "passed": population["recorded"] == population["graded"] == 96
        },
        "source_artifact_integrity": {"passed": not issues, "issues": len(issues)},
        "zero_nonsemantic_outcomes": {"passed": not any(r["status"] in NON_SEMANTIC for r in rows)},
        **difficulty_gates(cells),
    }
    return {
        "purpose": (
            "Repair-v7 development filter: equal six-related-repair mixture, "
            "one shared synthetic runtime"
        ),
        "population": population,
        **summaries,
        "common_interior_terra_tiers": common,
        "luna_diagnostic_floors": [
            key
            for key, cell in cells.items()
            if key.startswith("luna/")
            and (cell["exact_successes"] == 0 or cell["behavioral_successes"] == 0)
        ],
        "observations": rows,
        "artifact_issues": issues,
        "gates": gates,
        "decision": "admit" if all(g["passed"] for g in gates.values()) else "do-not-admit",
        "analysis_sha256": sha256(Path(__file__).read_bytes()),
        "shared_observable_classifier_sha256": CALCULATOR_SHA256,
        "interpretation": (
            "The same predefined equal fault mixture is pooled for every language. "
            "All tasks/tiers/modes remain visible; common interior tiers are secondary "
            "diagnostics, "
            "not admission gates. Six related repair scenarios share one runtime. "
            "This is descriptive development calibration, not language ranking "
            "or statistical power. "
            "Unknown usage/subscriptionUSD remains unavailable; ordinary correctable shell errors "
            "are tool diagnostics, not terminal provider/infrastructure outcomes."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("attempts", type=Path)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Preserve the prior analysis; choose a new output path")
    report = analyze(
        Plan.model_validate_json(args.plan.read_bytes()), args.attempts, Catalog(args.catalog)
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, indent=2) + "\n")
    print(
        json.dumps(
            {
                key: report[key]
                for key in ("decision", "population", "model_language", "gates", "artifact_issues")
            },
            indent=2,
        )
    )
    return 0 if report["decision"] == "admit" else 1


if __name__ == "__main__":
    raise SystemExit(main())
