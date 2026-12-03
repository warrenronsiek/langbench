# @feature reporting
# @spec docs/features/reporting.md
# @boundary Read-only retained observations, no model calls or candidate execution.
"""Apply algorithmic-depth calibration checks without changing prior cohorts."""

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from langbench.catalog.store import Catalog
from langbench.experiments.plan import Plan
from scripts import maintenance_analysis


def analyze(plan: Plan, directory: Path, catalog: Catalog) -> dict[str, Any]:
    """Audit the complete source protocol, then reject cell-level saturation."""
    report = maintenance_analysis.analyze(plan, directory, catalog)
    report["gates"]["frozen_depth_population"] = report["gates"].pop(
        "frozen_maintenance_population"
    )
    cells = report["groups"]["model_language"]
    expected = {
        f"{model}/{language}"
        for model in ("terra", "luna")
        for language in ("c", "javascript", "python", "rust")
    }
    observed = {
        name: {
            "scheduled": cell["scheduled"],
            "graded": cell["graded"],
            "successes": cell["successes"],
            "program_failures": cell["semantic_failures"],
        }
        for name, cell in cells.items()
    }
    report["gates"]["every_model_language_has_success_and_program_failure"] = {
        "passed": set(cells) == expected
        and all(
            cell["scheduled"] == cell["graded"] == 4
            and 1 <= cell["successes"] <= 3
            and 1 <= cell["semantic_failures"] <= 3
            for cell in cells.values()
        ),
        "required": (
            "Each of eight model/language cells has four graded tasks, at least one "
            "full success and one delivered-program failure."
        ),
        "observed": observed,
    }
    report.update(
        purpose=(
            "Algorithmic-depth v4 development calibration; adaptive suite history "
            "retained, no general language-ranking claim"
        ),
        decision="admit"
        if all(gate["passed"] for gate in report["gates"].values())
        else "do-not-admit",
        analysis_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        base_gate_calculator_sha256=hashlib.sha256(
            Path(maintenance_analysis.__file__).read_bytes()
        ).hexdigest(),
        interpretation=(
            "Admission is only an observed calibration range, not statistical power "
            "or independent confirmation. Four authored families and one conversation "
            "per cell are exploratory; every ceiling/floor is reported even when pooled rates vary."
        ),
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
        parser.error("Preserve the prior analysis and choose a new output path")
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
