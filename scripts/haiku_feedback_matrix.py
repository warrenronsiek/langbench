# @feature experiments
# @spec docs/features/experiments.md
# @entrypoint verify_companion
# @boundary Decode companion TOMLs and optional immutable plans; no freeze, registration or calls.
"""Verify Haiku's complete matched feedback matrix before any execution."""

import argparse
import json
import tomllib
from collections import Counter
from itertools import product
from pathlib import Path

from langbench.catalog.store import Catalog
from langbench.experiments.plan import (
    Attempt,
    Budget,
    ExperimentConfig,
    Plan,
    tree_digest,
    validate_plan,
)

PROJECT = Path(__file__).resolve().parents[1]
EXPERIMENT = PROJECT / "experiments/haiku-feedback-v1"
CATALOG = PROJECT / "catalogs/domain-check-feedback-v1"
CATALOG_SHA = "763aa2b0260c8bb2a4773d2fe7d83af498e468443adee9a348e20a7a91754e2d"
IMAGE = "sha256:f94e872acbe652168d2fa2a1fbf57f5432508534a50464d61e8efd0c4605555e"
LANGUAGES = ("c", "java", "javascript", "python", "rust")
REPRESENTATIONS = ("plain", "golfed")
MODEL = "haiku55"
COMPANION_BUDGET = Budget(
    max_turns=12,
    max_output_tokens=8192,
    max_reported_tokens=24000,
    max_seconds=240,
    tool_seconds=20,
    runtime_output_bytes=8192,
    program_seconds=10,
)
CLAUDE = {
    "provider": "claude-cli",
    "model": "claude-haiku-5-5",
    "reasoning_effort": "medium",
    "claude_cli": {
        "version": "2.1.319",
        "sha256": "1f53587e92dee8e089fa349188a4cda64fa34ace6e7b0ca2ee278ddaa3cc2ebd",
    },
}
Coordinate = tuple[str, str, int]


def verify_attempt_pairs(
    raw: tuple[Attempt, ...], checked: tuple[Attempt, ...], expected: set[Coordinate]
) -> int:
    for attempts in (raw, checked):
        keys = {(attempt.variant, attempt.model, attempt.repetition) for attempt in attempts}
        if len(attempts) != len(expected) or keys != expected:
            raise ValueError("Expected exact scheduled coordinates in both Haiku arms")
    identities = {attempt.id for attempt in (*raw, *checked)}
    if len(identities) != len(raw) + len(checked):
        raise ValueError("Haiku arms must have distinct attempt IDs")
    return len(expected)


def verify_companion(
    raw_plan: Path | None = None, checked_plan: Path | None = None
) -> dict[str, object]:
    if (raw_plan is None) != (checked_plan is None):
        raise ValueError("Pass both frozen plan paths together")
    catalog = Catalog(CATALOG)
    if tree_digest(catalog.root) != CATALOG_SHA:
        raise ValueError("Expanded catalog differs from the verified byte-exact revision")
    domains = Counter(task.domain for task in catalog.tasks)
    if domains != {"cs": 10, "business": 10}:
        raise ValueError("Expected ten CS and ten business task families")
    variants = {
        f"{task.id}/{language}/{style}"
        for task, language, style in product(catalog.tasks, LANGUAGES, REPRESENTATIONS)
    }
    if len(variants) != 200 or {variant.id for variant in catalog.variants()} != variants:
        raise ValueError("Expected the complete 200-variant cross-product")
    configs = []
    for arm, completion in (("raw", "model-stop"), ("checked", "compile-gated")):
        config = ExperimentConfig.model_validate(
            tomllib.loads((EXPERIMENT / f"{arm}.toml").read_text())
        )
        if (
            config.name != f"haiku-feedback-v1-{arm}"
            or config.interaction != "workspace-edit"
            or config.completion != completion
            or config.repetitions != 3
            or config.parallelism != 1
            or config.variants
            or config.budget != COMPANION_BUDGET
            or {
                label: model.model_dump(exclude_none=True) for label, model in config.models.items()
            }
            != {MODEL: CLAUDE}
        ):
            raise ValueError(f"Unexpected Haiku {arm} configuration")
        configs.append(config)
    if configs[0].model_dump(exclude={"name", "completion"}) != configs[1].model_dump(
        exclude={"name", "completion"}
    ):
        raise ValueError("Haiku arm configurations differ beyond name and completion policy")
    expected = set(product(variants, (MODEL,), range(3)))
    if raw_plan is not None and checked_plan is not None:
        plans = [Plan.model_validate_json(path.read_bytes()) for path in (raw_plan, checked_plan)]
        for plan, config in zip(plans, configs, strict=True):
            validate_plan(plan, catalog)
            if plan.image != IMAGE or plan.config != config:
                raise ValueError("Frozen plan differs from companion image/configuration")
        verify_attempt_pairs(plans[0].attempts, plans[1].attempts, expected)
    return {
        "configuration_validated": True,
        "frozen_plans_verified": raw_plan is not None,
        "image": IMAGE,
        "catalog_digest": CATALOG_SHA,
        "model": CLAUDE["model"],
        "variants_per_arm": len(variants),
        "scheduled_per_arm": len(expected),
        "matched_coordinates": len(expected),
        "total_new_slots": 2 * len(expected),
        "scheduled_per_language_per_arm": 120,
        "scheduled_per_domain_language_representation_per_arm": 30,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-plan", type=Path)
    parser.add_argument("--checked-plan", type=Path)
    args = parser.parse_args()
    print(json.dumps(verify_companion(args.raw_plan, args.checked_plan), indent=2))


if __name__ == "__main__":
    main()
