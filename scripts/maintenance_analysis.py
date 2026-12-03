# @feature reporting
# @spec docs/features/reporting.md
# @boundary Saved model artifacts only; never calls providers, Docker, Nexus, or generated code.
"""Apply the preregistered maintenance-v3 pilot gates to all 32 scheduled outcomes."""

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any

from langbench.catalog.store import Catalog
from langbench.experiments.plan import Plan
from scripts import challenge_analysis


def analyze(plan: Plan, directory: Path, catalog: Catalog) -> dict[str, Any]:
    """Reuse the complete source-evidence audit; apply only the declared v3 thresholds."""
    report = challenge_analysis.audit_population(plan, directory, catalog)
    overall = report["population"]
    models = report["groups"]["model"]
    rows = report["observations"]
    families = {row["task"] for row in rows}
    languages = {"python", "javascript", "rust", "c"}
    expected_cells = {
        (family, language, model)
        for family in families
        for language in languages
        for model in ("terra", "luna")
    }
    cells = Counter((row["task"], row["language"], row["model"]) for row in rows)
    valid_design = (
        len(rows) == 32
        and len(families) == 4
        and set(cells) == expected_cells
        and set(cells.values()) == {1}
        and set(plan.config.models) == {"terra", "luna"}
        and all(row["naming"] == "descriptive" for row in rows)
        and all(attempt.repetition == 0 for attempt in plan.attempts)
        and plan.config.interaction == "source-revision"
        and plan.config.repetitions == 1
        and plan.config.budget.max_turns == 3
        and plan.config.budget.max_seconds == 600
        and plan.config.budget.max_reported_tokens == 180000
        and plan.config.budget.max_output_tokens == "provider-default"
    )
    prohibited = {
        status: overall["outcomes"].get(status, 0)
        for status in sorted(challenge_analysis.NON_SEMANTIC)
    }
    gates = {
        "frozen_maintenance_population": {
            "passed": valid_design,
            "required": (
                "32 attempts: 4 families x 4 languages x Terra/Luna x 1 repetition, "
                "descriptive naming, 3 source revisions, 600 seconds, "
                "180000 reported tokens, provider-default output limit"
            ),
        },
        "complete_observations": {
            "passed": overall["recorded"] == 32,
            "observed": overall["recorded"],
            "required": 32,
        },
        "source_artifact_integrity": {
            "passed": not report["artifact_issues"],
            "issue_count": len(report["artifact_issues"]),
        },
        "zero_nonsemantic_failures": {
            "passed": not any(prohibited.values()),
            "outcomes": prohibited,
        },
        "at_least_29_of_32_three_revisions": {
            "passed": overall["three_revisions"] >= 29,
            "observed": overall["three_revisions"],
            "scheduled": 32,
            "required": 29,
        },
        "each_model_at_least_two_successes": {
            "passed": set(models) == {"terra", "luna"}
            and all(stats["successes"] >= 2 for stats in models.values()),
            "observed": {model: stats["successes"] for model, stats in models.items()},
        },
        "each_model_at_least_two_graded_program_failures": {
            "passed": set(models) == {"terra", "luna"}
            and all(stats["semantic_failures"] >= 2 for stats in models.values()),
            "observed": {model: stats["semantic_failures"] for model, stats in models.items()},
        },
        "pooled_failures_in_at_least_two_families": {
            "passed": len(report["pooled_semantic_failure_families"]) >= 2,
            "observed": len(report["pooled_semantic_failure_families"]),
            "required": 2,
        },
    }
    report.update(
        purpose="preregistered maintenance-v3 pilot admission audit; no calls or retries",
        decision="admit" if all(gate["passed"] for gate in gates.values()) else "do-not-admit",
        gates=gates,
        analysis_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        shared_source_audit_sha256=hashlib.sha256(
            Path(challenge_analysis.__file__).read_bytes()
        ).hexdigest(),
    )
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("attempts", type=Path)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("analysis output exists; preserve it and choose a new path")
    report = analyze(
        Plan.model_validate_json(args.plan.read_text()), args.attempts, Catalog(args.catalog)
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(
        json.dumps(
            {key: report[key] for key in ("decision", "population", "gates", "artifact_issues")},
            indent=2,
        )
    )
    return 0 if report["decision"] == "admit" else 1


if __name__ == "__main__":
    raise SystemExit(main())
