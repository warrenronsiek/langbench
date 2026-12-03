# @feature reporting
# @spec docs/features/reporting.md
from decimal import Decimal
from pathlib import Path

import pytest

from langbench.catalog.models import ProblemDomain, Representation
from langbench.catalog.store import Catalog
from langbench.experiments.plan import ExperimentConfig, freeze
from langbench.providers.api import ModelConfig
from scripts.domain_analysis import Accounting
from scripts.feedback_analysis import ArmObservation, FeedbackRow, _population, compare


def observation(identifier: str, repetition: int, arm: str, correct: bool | None) -> ArmObservation:
    recorded = correct is not None
    row = FeedbackRow.model_validate(
        {
            "id": identifier,
            "task": "business-quote",
            "model": "model",
            "domain": ProblemDomain.BUSINESS,
            "language": "java",
            "representation": Representation.PLAIN,
            "repetition": repetition,
            "recorded": recorded,
            "status": "completed" if recorded else "pending",
            "graded": recorded,
            "feature_checks": None,
            "regression_checks": None,
            "source_correct": correct,
            "normal_correct": correct,
            "unchanged": None,
            "clean_changed_wrong": False,
            "program_outcome": "ungraded",
            "result_sha256": None,
            "pending_state_sha256": None,
            "source_sha256": None,
            "compilation_checks": 0,
            "last_compilation_passed": None,
            "final_revision_compiled": None,
            "implementation_seconds": None,
            "infrastructure_seconds": None,
            "accounting": Accounting(
                trace_available=recorded,
                requests=int(recorded),
                known_tokens_lower_bound=0,
                unavailable_token_requests=int(recorded),
                reported_charge_subtotal=Decimal("0.02") if recorded else Decimal(0),
                unavailable_request_charges=0,
            ),
        }
    )
    return ArmObservation.model_validate(
        {"arm": arm, "plan_slot_id": "slot-" + identifier, "row": row.model_dump()}
    )


def test_checked_raw_pairs_preserve_pending_and_exact_ids() -> None:
    rows = [
        observation("raw1", 1, "java-raw", None),
        observation("checked0", 0, "java-checked", True),
        observation("raw0", 0, "java-raw", False),
        observation("checked1", 1, "java-checked", False),
    ]
    groups, contrasts = compare(rows)
    raw = next(group.statistics for group in groups if group.feedback == "raw")
    assert (raw.scheduled, raw.recorded, raw.graded, raw.pending) == (2, 1, 1, 1)
    assert raw.complete_reported_charge_total is None
    contrast = contrasts[0]
    assert contrast.statistics.scheduled_pairs == 2
    assert contrast.statistics.unavailable_pairs == 1
    assert contrast.statistics.both_graded.left_minus_right == 1
    assert contrast.statistics.both_graded.difference_fraction == "1/1"
    assert [(pair.left_id, pair.right_id) for pair in contrast.pairs] == [
        ("checked0", "raw0"),
        ("checked1", "raw1"),
    ]


def test_wrong_repetition_and_duplicate_factor_cannot_pair() -> None:
    checked = observation("checked0", 0, "java-checked", True)
    raw = observation("raw0", 0, "java-raw", False)
    with pytest.raises(ValueError, match="exact factor"):
        compare([checked, observation("raw1", 1, "java-raw", False)])
    with pytest.raises(ValueError, match="duplicate"):
        compare([checked, raw, observation("duplicate", 0, "java-raw", True)])


def test_legacy_factor_population_excludes_later_source_conditions() -> None:
    catalog = Catalog(Path("catalogs/domain-check-feedback-v1"))
    variants = tuple(variant.id for variant in catalog.variants() if variant.language == "java")
    plan = freeze(
        ExperimentConfig(
            name="legacy-java-factor-check",
            models={
                f"model-{i}": ModelConfig(
                    provider="responses", model="test", api_key_env="TEST_UNUSED_KEY"
                )
                for i in range(4)
            },
            variants=variants,
            repetitions=3,
        ),
        catalog,
        "sha256:test",
    )
    assert len(_population(plan, catalog, ("java",))) == 480
