# @feature reporting
# @spec docs/features/reporting.md
# @boundary Read-only artifact analysis; never calls models, Docker, Nexus, or generated code.
"""Apply preregistered calibration gates without modifying the frozen harness or observations."""

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from pydantic import TypeAdapter

from langbench.catalog.store import Catalog
from langbench.execution.grading import Grade
from langbench.execution.submission import source_packet
from langbench.experiments.plan import Attempt, Plan, tree_digest
from langbench.experiments.runner import AttemptResult
from langbench.providers.api import SourceSubmission, Turn

NON_SEMANTIC = {
    "infrastructure_error",
    "provider_error",
    "submission_error",
    "refused",
    "truncated",
}


def audit_source_attempt(
    plan: Plan, attempt: Attempt, directory: Path, catalog: Catalog, result: AttemptResult
) -> list[str]:
    """Return exact candidate hashes only after context, protocol, and application checks."""
    variant = catalog.variant(attempt.variant)
    task = catalog.task(variant.task)
    if result.attempt != attempt or (
        result.catalog_digest,
        result.harness_digest,
        result.image,
    ) != (plan.catalog_digest, plan.harness_digest, plan.image):
        raise ValueError("result identity or frozen input binding differs from plan")
    if result.tool_calls or any(turn.calls for turn in result.turns):
        raise ValueError("source-only attempt contains model tool calls")
    if any(turn.model != plan.config.models[attempt.model].model for turn in result.turns):
        raise ValueError("served model differs from frozen selected model")
    saved_turns = TypeAdapter(tuple[Turn, ...]).validate_json(
        (directory / "turns.json").read_text()
    )
    if saved_turns != result.turns:
        raise ValueError("normalized turn evidence differs from result")
    if result.status in NON_SEMANTIC:
        if result.grade is not None:
            raise ValueError("nonsemantic terminal outcome carries a hidden semantic grade")
        return []
    if result.grade is None or not result.turns:
        raise ValueError("delivered outcome lacks a final grade or source turn")
    if len(result.turns) > plan.config.budget.max_turns or (
        result.status == "completed" and len(result.turns) != plan.config.budget.max_turns
    ):
        raise ValueError("completed source attempt did not use every declared revision")
    initial = (directory / "prompt.txt").read_bytes()
    if hashlib.sha256(initial).hexdigest() != result.prompt_digest:
        raise ValueError("initial prompt digest mismatch")
    with TemporaryDirectory(prefix="langbench-analysis-public-") as temporary:
        workspace = Path(temporary) / "work"
        catalog.materialize(variant, workspace)
        expected_initial = source_packet(catalog, variant, workspace).encode("utf-8")
    if initial != expected_initial:
        raise ValueError("initial prompt differs from complete public-only packet")
    revision_root = directory / "revisions"
    expected_rounds = {str(index) for index in range(1, len(result.turns) + 1)}
    if {path.name for path in revision_root.iterdir()} != expected_rounds:
        raise ValueError("source revision inventory differs from returned turns")
    hashes = []
    previous_public = None
    final_source = b""
    public_signature = [
        (case.id, case.kind, case.requirement, case.stdout) for case in task.examples
    ]
    for index, turn in enumerate(result.turns, 1):
        if turn.termination != "complete":
            raise ValueError("graded source turn has a noncomplete provider envelope")
        revision = revision_root / str(index)
        if {path.name for path in revision.iterdir()} != {
            "prompt.txt",
            "source.txt",
            "source.sha256",
            "public-grade.json",
        }:
            raise ValueError(
                "source revision lacks exact prompt/source/digest/public-feedback inventory"
            )
        prompt = (revision / "prompt.txt").read_bytes()
        if index == 1:
            if prompt != initial:
                raise ValueError("first revision prompt differs from initial public packet")
        else:
            feedback = json.loads(prompt)
            if (
                not isinstance(feedback, dict)
                or set(feedback) != {"public_feedback", "instruction"}
                or not isinstance(feedback["instruction"], str)
                or feedback["public_feedback"] != previous_public
            ):
                raise ValueError("revision prompt differs from prior public-only feedback")
        submission = SourceSubmission.model_validate_json(turn.text)
        final_source = (revision / "source.txt").read_bytes()
        if final_source != submission.source.encode("utf-8") or len(final_source) > 262144:
            raise ValueError("saved revision differs from strict structured source answer")
        digest = hashlib.sha256(final_source).hexdigest()
        if digest != (revision / "source.sha256").read_text().strip():
            raise ValueError("revision SHA-256 mismatch")
        hashes.append(digest)
        public = Grade.model_validate_json((revision / "public-grade.json").read_text())
        if [
            (case.id, case.kind, case.requirement, case.expected) for case in public.cases
        ] != public_signature:
            raise ValueError(
                "revision feedback case population differs from authored public examples"
            )
        if any(case.passed != (case.actual == case.expected) for case in public.cases):
            raise ValueError("public case verdict disagrees with exact expected output")
        previous_public = public.model_dump(mode="json")
    if (directory / "submission.txt").read_bytes() != final_source or (
        result.source_digest != hashlib.sha256(final_source).hexdigest()
    ):
        raise ValueError("final applied source differs from last validated revision")
    hidden_signature = [(case.id, case.kind, case.requirement, case.stdout) for case in task.cases]
    if [
        (case.id, case.kind, case.requirement, case.expected) for case in result.grade.cases
    ] != hidden_signature:
        raise ValueError("final grading case population differs from frozen hidden cases")
    if any(case.passed != (case.actual == case.expected) for case in result.grade.cases):
        raise ValueError("hidden case verdict disagrees with exact expected output")
    return hashes


def population(rows: list[dict[str, Any]]) -> dict[str, Any]:
    graded = [row for row in rows if row["graded"]]
    successes = sum(row["success"] for row in graded)
    return {
        "scheduled": len(rows),
        "recorded": sum(row["recorded"] for row in rows),
        "missing": sum(not row["recorded"] for row in rows),
        "graded": len(graded),
        "successes": successes,
        "semantic_failures": len(graded) - successes,
        "scheduled_success_rate": successes / len(rows) if rows else None,
        "graded_success_rate": successes / len(graded) if graded else None,
        "three_revisions": sum(row["three_revisions"] for row in rows),
        "outcomes": dict(sorted(Counter(row["status"] for row in rows).items())),
        "categories": dict(sorted(Counter(row["category"] for row in rows).items())),
        "known_tokens_lower_bound": sum(row["known_tokens"] or 0 for row in rows),
        "complete_token_accounting": sum(row["total_tokens"] is not None for row in rows),
        "allocated_subscription_usd": None,
    }


def audit_population(plan: Plan, directory: Path, catalog: Catalog) -> dict[str, Any]:
    """Audit all scheduled source outcomes independently of versioned admission thresholds."""
    issues = []
    if tree_digest(catalog.root) != plan.catalog_digest:
        issues.append("catalog bytes differ from frozen plan")
    expected_ids = {attempt.id for attempt in plan.attempts}
    if len(expected_ids) != len(plan.attempts):
        issues.append("duplicate scheduled attempt identities")
    for path in sorted(directory.glob("*/result.json")):
        if path.parent.name not in expected_ids:
            issues.append(f"unplanned or duplicate result directory: {path.parent.name}")
    rows = []
    for attempt in plan.attempts:
        task, language, naming = attempt.variant.split("/")
        row: dict[str, Any] = {
            "attempt_id": attempt.id,
            "model": attempt.model,
            "task": task,
            "language": language,
            "naming": naming,
            "recorded": False,
            "status": "missing",
            "category": "missing",
            "graded": False,
            "success": False,
            "three_revisions": False,
            "source_sha256": [],
            "known_tokens": None,
            "total_tokens": None,
        }
        result_path = directory / attempt.id / "result.json"
        if not result_path.is_file():
            rows.append(row)
            continue
        try:
            result = AttemptResult.model_validate_json(result_path.read_text())
            row.update(
                recorded=True,
                status=result.status,
                known_tokens=result.known_tokens,
                total_tokens=result.total_tokens,
            )
            hashes = audit_source_attempt(plan, attempt, result_path.parent, catalog, result)
            row.update(source_sha256=hashes, three_revisions=len(hashes) == 3)
            if result.status in NON_SEMANTIC:
                row["category"] = result.status
            else:
                assert result.grade is not None
                row.update(graded=True, success=result.grade.success)
                if result.grade.success:
                    row["category"] = "success"
                elif result.grade.build.exit_code != 0:
                    row["category"] = "compile_failure"
                elif result.grade.execution is None or result.grade.execution.exit_code != 0:
                    row["category"] = "execution_failure"
                elif result.grade.protocol_error is not None:
                    row["category"] = "execution_output_protocol_failure"
                else:
                    row["category"] = "wrong_answer"
        except (ValueError, OSError, UnicodeError) as failure:
            # Validation exceptions may include source text; retain safe classification only.
            detail = str(failure) if type(failure) is ValueError else type(failure).__name__
            issues.append(f"{attempt.id}: {detail}")
            row["category"] = "artifact_error"
        rows.append(row)
    grouped: dict[str, dict[str, list[dict[str, Any]]]] = {
        kind: defaultdict(list)
        for kind in ("model", "language", "task", "model_language", "model_task")
    }
    for row in rows:
        for kind, key in (
            ("model", row["model"]),
            ("language", row["language"]),
            ("task", row["task"]),
            ("model_language", row["model"] + "/" + row["language"]),
            ("model_task", row["model"] + "/" + row["task"]),
        ):
            grouped[kind][key].append(row)
    groups = {
        kind: {key: population(group) for key, group in sorted(values.items())}
        for kind, values in grouped.items()
    }
    overall = population(rows)
    failures = sorted({row["task"] for row in rows if row["graded"] and not row["success"]})
    return {
        "catalog_digest": plan.catalog_digest,
        "harness_digest": plan.harness_digest,
        "population": overall,
        "groups": groups,
        "pooled_semantic_failure_families": failures,
        "artifact_issues": issues,
        "observations": rows,
    }


def analyze(plan: Plan, directory: Path, catalog: Catalog) -> dict[str, Any]:
    """Apply v2 gates; archived v2 results retain their original exact calculator bytes."""
    audited = audit_population(plan, directory, catalog)
    overall = audited["population"]
    groups = audited["groups"]
    rows = audited["observations"]
    failures = audited["pooled_semantic_failure_families"]
    issues = audited["artifact_issues"]
    model_stats = groups["model"]
    family_cells = Counter(attempt.variant.split("/")[0] for attempt in plan.attempts)
    models = plan.config.models
    design_valid = (
        len(rows) == 40
        and set(models) == {"terra", "luna"}
        and len(family_cells) == 10
        and set(family_cells.values()) == {4}
        and len({attempt.variant for attempt in plan.attempts}) == 20
        and all(row["naming"] == "descriptive" for row in rows)
        and all(stats["scheduled"] == 20 for stats in model_stats.values())
        and plan.config.interaction == "source-revision"
        and plan.config.repetitions == 1
        and plan.config.budget.max_turns == 3
        and plan.config.budget.max_seconds == 600
        and plan.config.budget.max_reported_tokens == 180000
        and plan.config.budget.max_output_tokens == "provider-default"
    )
    prohibited = {status: overall["outcomes"].get(status, 0) for status in sorted(NON_SEMANTIC)}
    gates = {
        "frozen_calibration_population": {
            "passed": design_valid,
            "required": (
                "40 attempts, 10 families, 2 descriptive language variants/family, "
                "2 models, 1 repetition, 3 source revisions, 600 seconds, "
                "180000 reported tokens, provider-default output limit"
            ),
        },
        "complete_observations": {
            "passed": overall["recorded"] == 40,
            "recorded": overall["recorded"],
            "required": 40,
        },
        "source_artifact_integrity": {"passed": not issues, "issue_count": len(issues)},
        "zero_nonsemantic_failures": {
            "passed": not any(prohibited.values()),
            "outcomes": prohibited,
        },
        "at_least_90_percent_three_revisions": {
            "passed": overall["three_revisions"] >= 36,
            "observed": overall["three_revisions"],
            "scheduled": 40,
            "required": 36,
        },
        "each_model_at_least_two_successes": {
            "passed": set(model_stats) == {"terra", "luna"}
            and all(stats["successes"] >= 2 for stats in model_stats.values()),
            "observed": {key: stats["successes"] for key, stats in model_stats.items()},
        },
        "each_model_at_least_two_semantic_failures": {
            "passed": set(model_stats) == {"terra", "luna"}
            and all(stats["semantic_failures"] >= 2 for stats in model_stats.values()),
            "observed": {key: stats["semantic_failures"] for key, stats in model_stats.items()},
        },
        "pooled_failures_in_at_least_four_families": {
            "passed": len(failures) >= 4,
            "observed": len(failures),
            "required": 4,
        },
    }
    return {
        "purpose": (
            "preregistered challenge-v2 calibration admission audit; no model calls or retries"
        ),
        "decision": "admit" if all(gate["passed"] for gate in gates.values()) else "do-not-admit",
        "catalog_digest": plan.catalog_digest,
        "harness_digest": plan.harness_digest,
        "analysis_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "population": overall,
        "groups": groups,
        "gates": gates,
        "pooled_semantic_failure_families": failures,
        "artifact_issues": issues,
        "observations": rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("attempts", type=Path)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("analysis output already exists; retain prior reports and choose a new path")
    plan = Plan.model_validate_json(args.plan.read_text())
    report = analyze(plan, args.attempts, Catalog(args.catalog))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(
        json.dumps(
            {
                "decision": report["decision"],
                "population": report["population"],
                "gates": report["gates"],
            },
            indent=2,
        )
    )
    return 0 if report["decision"] == "admit" else 1


if __name__ == "__main__":
    raise SystemExit(main())
