# @feature reporting
# @spec docs/features/reporting.md
# @boundary Read-only complete saved Grades and edit evidence; never executes a candidate.
"""Keep exact IR, full behavior and state/effect evidence separate in control-v6."""

import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from langbench.catalog.store import Catalog
from langbench.execution.grading import Grade
from langbench.experiments.plan import Plan
from langbench.experiments.runner import AttemptResult
from langbench.reporting.edit_replay import audit_source_edits

LANGUAGES = {"python", "javascript", "rust", "c"}
MODELS = {"terra", "luna"}
NON_SEMANTIC = {
    "infrastructure_error",
    "provider_error",
    "submission_error",
    "refused",
    "truncated",
}


@dataclass(frozen=True)
class Observable:
    full: str
    core: tuple[Any, ...]
    fuel: int
    metadata: tuple[int, ...]


def observable(line: str, *, extended: bool) -> Observable:
    """Require the entire bounded prefix grammar before admitting a state witness."""
    tokens = line.split(" ")
    index = 0
    references = []
    continuation_values = []

    def token() -> str:
        nonlocal index
        if index >= len(tokens):
            raise ValueError("incomplete observable")
        value = tokens[index]
        index += 1
        return value

    def label(expected: str) -> None:
        if token() != expected:
            raise ValueError("observable label differs")

    def number(low: int, high: int) -> int:
        word = token()
        if re.fullmatch(r"0|-?[1-9][0-9]*", word) is None:
            raise ValueError("noncanonical observable integer")
        value = int(word)
        if not low <= value <= high:
            raise ValueError("observable integer outside domain")
        return value

    def value(remaining: list[int]) -> tuple[Any, ...]:
        remaining[0] -= 1
        if remaining[0] < 0:
            raise ValueError("expanded value exceeds63")
        tag = token()
        if tag == "P":
            return tag, value(remaining), value(remaining)
        if tag == "U":
            return (tag,)
        domains = {"I": (-1000, 1000), "B": (0, 1), "C": (0, 47), "R": (0, 31)}
        if extended:
            domains["K"] = (0, 299)
        if tag not in domains:
            raise ValueError("unknown value tag")
        identity = number(*domains[tag])
        if tag == "R":
            references.append(identity)
        elif tag == "K":
            continuation_values.append(identity)
        return tag, identity

    status = token()
    if status == "OK":
        result: tuple[Any, ...] = ("OK", value([63]))
    elif status == "ERROR":
        reason = token()
        if reason not in {"FUEL", "UNBOUND", "TYPE", "HEAP", "VALUE"} | (
            {"INPUT"} if extended else set()
        ):
            raise ValueError("unknown source failure")
        result = ("ERROR", reason)
    else:
        raise ValueError("unknown source status")
    label("F")
    fuel = number(0, 300)
    label("T")
    trace = tuple(value([63]) for _ in range(number(0, 300)))
    label("H")
    heap_count = number(0, 32)
    heap = []
    for identity in range(heap_count):
        if number(0, 31) != identity:
            raise ValueError("heap identities are not complete ascending IDs")
        heap.append(value([63]))
    metadata: tuple[int, ...] = ()
    if any(identity >= heap_count for identity in references):
        raise ValueError("unallocated visible reference identity")
    if extended:
        label("K")
        captures = number(0, 300)
        label("W")
        winds = number(0, 300)
        label("A")
        active = tuple(number(0, winds - 1) for _ in range(number(0, winds)))
        if len(set(active)) != len(active):
            raise ValueError("duplicate active wind identity")
        if any(identity >= captures for identity in continuation_values):
            raise ValueError("unallocated continuation identity")
        metadata = captures, winds, *active
    if index != len(tokens):
        raise ValueError("extra observable tokens")
    return Observable(line, (*result, trace, tuple(heap)), fuel, metadata)


def case_observables(line: str, mode: str) -> tuple[Observable, ...]:
    if mode in {"0", "2"}:
        return (observable(line, extended=mode == "2"),)
    if not line.startswith("IR "):
        raise ValueError("missing full IR")
    answers: tuple[str, ...]
    if mode == "5":
        ir, first = line[3:].split(" RUN1 ")
        first, second = first.split(" RUN2 ")
        answers = first, second
    else:
        ir, answer = line[3:].split(" RUN ")
        answers = (answer,)
    if not ir or any(re.fullmatch(r"-?(0|[1-9][0-9]*)", t) is None for t in ir.split(" ")):
        raise ValueError("missing numeric IR")
    return tuple(observable(answer, extended=mode != "1") for answer in answers)


def effect_core(observation: Observable) -> tuple[Any, ...]:
    """Opaque closure/capture labels alone do not prove incorrect control effects."""

    def identity_free(value: tuple[Any, ...]) -> tuple[Any, ...]:
        if value[0] in {"C", "K"}:
            return (value[0],)
        if value[0] == "P":
            return "P", identity_free(value[1]), identity_free(value[2])
        return value

    status, result, trace, heap = observation.core
    return (
        status,
        identity_free(result) if status == "OK" else result,
        tuple(identity_free(value) for value in trace),
        tuple(identity_free(value) for value in heap),
    )


def fuel_termination_only(actual: Observable, expected: Observable) -> bool:
    actual_core, expected_core = effect_core(actual), effect_core(expected)
    return (actual_core[:2] == ("ERROR", "FUEL")) != (
        expected_core[:2] == ("ERROR", "FUEL")
    ) and actual_core[2:] == expected_core[2:]


def _control_observation(grade: Grade, modes: dict[str, str]) -> dict[str, Any]:
    """A whole-stream failure never establishes a completed control-state witness."""
    normal = (
        grade.build.status == "exited"
        and grade.build.exit_code == 0
        and grade.execution is not None
        and grade.execution.status == "exited"
        and grade.execution.exit_code == 0
        and grade.protocol_error is None
    )
    counts = Counter(
        {
            key: 0
            for key in (
                "control_cases",
                "behavior_matches",
                "observable_mismatches",
                "state_effect_mismatches",
                "metadata_only_differences",
                "fuel_only_differences",
                "fuel_termination_only_differences",
                "identity_only_differences",
                "ir_rejections",
                "unsupported",
                "missing_or_invalid_output",
                "legacy_cases",
                "legacy_mismatches",
                "witness_only_cases",
            )
        }
    )
    for case in grade.cases:
        mode = modes[case.id]
        if mode in {"0", "1"}:
            counts["legacy_cases"] += 1
            counts["legacy_mismatches"] += not case.passed
            continue
        counts["control_cases"] += 1
        if case.expected.startswith("IR_ERROR "):
            counts["behavior_matches"] += case.passed
            counts["ir_rejections"] += not case.passed
            continue
        expected = case_observables(case.expected, mode)
        actual = None
        if case.actual is not None:
            try:
                actual = case_observables(case.actual, mode)
            except (ValueError, IndexError):
                pass
        if actual is None:
            category = (
                "ir_rejections"
                if (case.actual or "").startswith("IR_ERROR ")
                else (
                    "unsupported" if case.actual == "UNSUPPORTED" else "missing_or_invalid_output"
                )
            )
            counts[category] += 1
        elif actual == expected:
            counts["behavior_matches"] += 1
            counts["witness_only_cases"] += not case.passed
        else:
            counts["observable_mismatches"] += 1
            different_effects = [
                (a, e)
                for a, e in zip(actual, expected, strict=True)
                if effect_core(a) != effect_core(e)
            ]
            if any(not fuel_termination_only(a, e) for a, e in different_effects):
                counts["state_effect_mismatches"] += 1
            elif different_effects:
                counts["fuel_termination_only_differences"] += 1
            elif tuple(a.core for a in actual) != tuple(e.core for e in expected):
                counts["identity_only_differences"] += 1
            elif tuple(a.fuel for a in actual) != tuple(e.fuel for e in expected):
                counts["fuel_only_differences"] += 1
            else:
                counts["metadata_only_differences"] += 1
    state_mismatches = counts["state_effect_mismatches"]
    if not normal:
        counts["state_effect_mismatches"] = 0
    behavior = (
        normal
        and counts["control_cases"] > 0
        and counts["behavior_matches"] == counts["control_cases"]
        and not counts["legacy_mismatches"]
    )
    return {
        **counts,
        "normal_execution": normal,
        "behavioral_success": behavior,
        "witness_only_failure": behavior and not grade.success,
        "unconfirmed_state_effect_differences": state_mismatches if not normal else 0,
    }


def control_observation(grade: Grade, modes: dict[str, str]) -> dict[str, Any]:
    """Retain per-mode diagnostics using the original whole-stream execution state."""
    return {
        **_control_observation(grade, modes),
        "per_mode": {
            mode: _control_observation(
                grade.model_copy(
                    update={"cases": tuple(c for c in grade.cases if modes[c.id] == mode)}
                ),
                modes,
            )
            for mode in sorted({modes[c.id] for c in grade.cases})
        },
    }


def difficulty_gates(cells: dict[str, Any]) -> dict[str, Any]:
    expected = {f"{m}/{language}" for m in MODELS for language in LANGUAGES}
    complete = set(cells) == expected and all(
        c["scheduled"] == c["graded"] == 6 for c in cells.values()
    )
    primary = [cell for key, cell in cells.items() if key.startswith("terra/")]
    diagnostic = [cell for key, cell in cells.items() if key.startswith("luna/")]
    return {
        "primary_no_exact_ceiling_or_floor": {
            "passed": complete and all(1 <= c["exact_successes"] <= 5 for c in primary),
            "required": "Each Terra/language has1..5 exact successes in6",
        },
        "primary_no_behavioral_ceiling_or_floor": {
            "passed": complete and all(1 <= c["behavioral_successes"] <= 5 for c in primary),
            "required": "Each Terra/language has1..5 full behavioral successes in6",
        },
        "primary_actual_state_effect_witness": {
            "passed": complete and all(c["state_effect_mismatch_attempts"] >= 1 for c in primary),
            "required": "Each Terra/language has a complete normally exited "
            "result/trace/heap disagreement",
        },
        "diagnostic_no_ceiling": {
            "passed": complete
            and all(c["exact_successes"] < 6 and c["behavioral_successes"] < 6 for c in diagnostic),
            "required": "Every Luna/language has fewerthan6 exact and behavioral "
            "successes; floors remain explicit",
        },
    }


def analyze(plan: Plan, directory: Path, catalog: Catalog) -> dict[str, Any]:
    replay = audit_source_edits(plan, catalog, directory)
    rows = []
    issues = list(replay.artifact_issues)
    for attempt, audited in zip(plan.attempts, replay.attempts, strict=True):
        task, language, naming = attempt.variant.split("/")
        row: dict[str, Any] = {
            **audited.model_dump(mode="json"),
            "model": attempt.model,
            "task": task,
            "language": language,
            "naming": naming,
            "success": False,
            "known_tokens": None,
        }
        issues.extend(f"{attempt.id}: {issue}" for issue in audited.artifact_issues)
        if audited.recorded and not audited.artifact_issues:
            result = AttemptResult.model_validate_json(
                (directory / attempt.id / "result.json").read_bytes()
            )
            row["known_tokens"] = result.known_tokens
            row["success"] = result.grade is not None and result.grade.success
            if audited.graded:
                assert result.grade is not None
                modes = {case.id: case.stdin.split()[0] for case in catalog.task(task).cases}
                if set(modes.values()) != set("012345"):
                    issues.append(f"{attempt.id}: task does not contain all six required modes")
                try:
                    row.update(control_observation(result.grade, modes))
                except (ValueError, KeyError, IndexError) as failure:
                    issues.append(f"{attempt.id}: observable audit {type(failure).__name__}")
        rows.append(row)
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[f"{row['model']}/{row['language']}"].append(row)
    cells = {
        key: {
            "scheduled": len(group),
            "graded": sum(r["graded"] for r in group),
            "exact_successes": sum(r["success"] for r in group),
            "behavioral_successes": sum(r.get("behavioral_success", False) for r in group),
            "state_effect_mismatch_attempts": sum(
                r.get("state_effect_mismatches", 0) > 0 for r in group
            ),
        }
        for key, group in sorted(grouped.items())
    }
    budget = plan.config.budget
    configured = {
        k: (m.provider, m.model, m.reasoning_effort) for k, m in plan.config.models.items()
    }
    expected = {
        (f"reentrant-control/{language}/descriptive", m, r)
        for language in LANGUAGES
        for m in MODELS
        for r in range(6)
    }
    actual = Counter((a.variant, a.model, a.repetition) for a in plan.attempts)
    design = (
        set(actual) == expected
        and set(actual.values()) == {1}
        and configured
        == {
            "terra": ("codex", "gpt-6.1-terra", "medium"),
            "luna": ("codex", "gpt-6-luna", "medium"),
        }
        and plan.config.interaction == "source-edits"
        and plan.config.repetitions == 6
        and plan.config.parallelism == 4
        and budget.max_turns == 3
        and budget.max_seconds == 1200
        and budget.max_reported_tokens == 720000
        and budget.max_output_tokens == "provider-default"
        and budget.runtime_output_bytes == 1048576
        and budget.program_seconds == 30
        and all(
            model.codex is not None
            and model.codex.version == "codex-cli 0.162.1"
            and model.codex.sha256
            == "74c6a6d263f40d65f99c27a815275f5b4ed0bcc2baecc396b4cf3255498bdfc0"
            for model in plan.config.models.values()
        )
    )
    population = {
        "scheduled": len(plan.attempts),
        "recorded": replay.recorded,
        "graded": replay.graded,
        "exact_successes": sum(r["success"] for r in rows),
        "behavioral_successes": sum(r.get("behavioral_success", False) for r in rows),
        "applied_revisions": sum(r["applied_revisions"] for r in rows),
        "three_revisions": sum(r["applied_revisions"] == 3 for r in rows),
        "outcomes": dict(Counter(r["status"] for r in rows)),
        "known_tokens_lower_bound": sum(r["known_tokens"] or 0 for r in rows),
        "complete_token_total": None,
        "allocated_subscription_usd": None,
    }
    gates = {
        "frozen_design": {"passed": design},
        "complete_48_observations": {"passed": replay.recorded == replay.graded == 48},
        "source_artifact_integrity": {
            "passed": replay.passed and not issues,
            "issues": len(issues),
        },
        "zero_nonsemantic_outcomes": {"passed": not any(r["status"] in NON_SEMANTIC for r in rows)},
        "at_least44_three_revisions": {"passed": population["three_revisions"] >= 44},
        **difficulty_gates(cells),
    }
    return {
        "purpose": "Control-v6 development calibration, one shared synthetic maintenance family",
        "population": population,
        "model_language": cells,
        "observations": rows,
        "artifact_issues": issues,
        "gates": gates,
        "luna_diagnostic_floors": [
            k
            for k, c in cells.items()
            if k.startswith("luna/") and (not c["exact_successes"] or not c["behavioral_successes"])
        ],
        "decision": "admit" if all(g["passed"] for g in gates.values()) else "do-not-admit",
        "analysis_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "interpretation": "Descriptive development filter, not independent tasks or a general "
        "language ranking. Luna floors cannot support its language comparison. Partial output "
        "and IR/fuel/metadata-only mismatches do not establish the primary state/effect gate.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("attempts", type=Path)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Preserve prior analysis and choose a new output path")
    report = analyze(
        Plan.model_validate_json(args.plan.read_bytes()), args.attempts, Catalog(args.catalog)
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, indent=2) + "\n")
    print(
        json.dumps(
            {
                k: report[k]
                for k in ("decision", "population", "model_language", "gates", "artifact_issues")
            },
            indent=2,
        )
    )
    return 0 if report["decision"] == "admit" else 1


if __name__ == "__main__":
    raise SystemExit(main())
