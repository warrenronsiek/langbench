# @feature reporting
# @spec docs/features/reporting.md
from decimal import Decimal


def test_cost_includes_failures_and_never_turns_missing_accounting_into_zero() -> None:
    from langbench.reporting.summary import Observation, summarize

    rows = (
        Observation(
            group="python/descriptive",
            task="ledger",
            status="completed",
            graded=True,
            success=True,
            tokens=100,
            cost_usd=Decimal("0.01"),
        ),
        Observation(
            group="python/descriptive",
            task="ledger",
            status="completed",
            graded=True,
            success=False,
            tokens=200,
            cost_usd=Decimal("0.02"),
        ),
        Observation(
            group="python/descriptive",
            task="policy",
            status="provider_error",
            graded=False,
            success=False,
            tokens=None,
            cost_usd=None,
        ),
    )
    summary = summarize(rows)[0]
    assert summary.attempts == 3
    assert summary.graded == 2
    assert summary.successes == 1
    assert summary.observed_success_rate == 1 / 3
    assert summary.graded_success_rate == 1 / 2
    assert summary.known_tokens == 300
    assert summary.unknown_usage == 1
    assert summary.cost_per_success_usd is None
    assert summary.known_cost_usd == Decimal("0.03")
    assert summary.distinct_tasks == 2


def test_zero_successes_have_no_cost_per_success() -> None:
    from langbench.reporting.summary import Observation, summarize

    summary = summarize(
        (
            Observation(
                group="c/short",
                task="ledger",
                status="completed",
                graded=True,
                success=False,
                tokens=100,
                cost_usd=Decimal("0.01"),
            ),
        )
    )[0]
    assert summary.cost_per_success_usd is None


def test_source_producing_refusal_counts_as_graded_and_reports_failure_kind() -> None:
    from langbench.reporting.summary import Observation, summarize

    result = summarize(
        (
            Observation(
                group="terra/rust/short",
                task="ledger",
                status="refused",
                graded=True,
                success=False,
                tokens=10,
                cost_usd=Decimal("0.001"),
            ),
        )
    )[0]
    assert result.graded == 1
    assert result.graded_success_rate == 0
    assert result.outcomes == {"refused": 1}


def test_partial_lower_bounds_contribute_without_double_counting_complete_totals() -> None:
    from langbench.reporting.summary import Observation, summarize

    rows = (
        Observation(
            group="terra/python/short",
            task="ledger",
            status="completed",
            graded=True,
            success=True,
            tokens=130,
            cost_usd=Decimal("0.000219"),
            known_tokens=130,
            known_cost_usd=Decimal("0.000219"),
        ),
        Observation(
            group="terra/python/short",
            task="policy",
            status="provider_error",
            graded=False,
            success=False,
            tokens=None,
            cost_usd=None,
            known_tokens=260,
            known_cost_usd=Decimal("0.000438"),
        ),
    )
    result = summarize(rows)[0]
    assert result.known_tokens == 390
    assert result.known_cost_usd == Decimal("0.000657")
    assert result.unknown_usage == 1 and result.unknown_cost == 1
    assert result.cost_per_success_usd is None
    assert result.successes == 1 and result.attempts == 2


def test_observation_recovers_legacy_known_tokens_without_inventing_partial_prices() -> None:
    from langbench.experiments.runner import AttemptResult
    from langbench.reporting.summary import Observation

    result = AttemptResult.model_validate(
        {
            "attempt": {
                "id": "old-attempt",
                "variant": "ledger/python/short",
                "model": "terra",
                "repetition": 0,
            },
            "started_at": "2026-10-31T00:00:00Z",
            "image": "sha256:old",
            "catalog_digest": "old",
            "harness_digest": "old",
            "prompt_digest": "old",
            "source_digest": None,
            "status": "provider_error",
            "error": "HTTP 429",
            "turns": [
                {
                    "text": "",
                    "calls": [],
                    "usage": {"input": 100, "output": 30, "cached_input": 0},
                    "model": "old-model",
                    "stop": "completed",
                }
            ],
            "tool_calls": 0,
            "implementation_seconds": 1,
            "grade": None,
            "total_tokens": None,
            "cost_usd": None,
        }
    )
    observation = Observation.from_result(result)
    assert observation.known_tokens == 130
    assert observation.tokens is None
    assert observation.known_cost_usd is None and observation.cost_usd is None
    updated = result.model_copy(update={"known_tokens": 130, "known_cost_usd": Decimal("0.000219")})
    assert Observation.from_result(updated).known_cost_usd == Decimal("0.000219")
