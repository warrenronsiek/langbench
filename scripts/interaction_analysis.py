# @feature reporting
# @spec docs/features/reporting.md
# @entrypoint analyze
# @boundary V9 observations reuse the exact frozen three-domain scoring implementation.
"""Analyze the fresh V9 interaction corpus with unchanged V8 admission rules."""

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from langbench.catalog.store import Catalog
from langbench.experiments.plan import Plan
from scripts import integration_analysis

FROZEN_CALCULATOR = "e582f8aff54faa980edecbfca896968701041d92e5593dcb51660db5c5142358"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def analyze(plan: Plan, directory: Path, catalog: Catalog) -> dict[str, Any]:
    if sha256(Path(integration_analysis.__file__)) != FROZEN_CALCULATOR:
        raise ValueError("frozen integration calculator drifted")
    return {
        **integration_analysis.analyze(plan, directory, catalog),
        "purpose": "V9 interaction coverage under unchanged three-domain integration contracts",
        "analysis_sha256": sha256(Path(__file__)),
        "shared_integration_analysis_sha256": FROZEN_CALCULATOR,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("attempts", type=Path)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("preserve prior analysis; select a new output path")
    report = analyze(
        Plan.model_validate_json(args.plan.read_bytes()), args.attempts, Catalog(args.catalog)
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("decision", "population", "gates")}, indent=2))
    return 0 if report["decision"] == "admit" else 1


if __name__ == "__main__":
    raise SystemExit(main())
