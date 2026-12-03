# @feature reporting
# @spec docs/features/reporting.md
from langbench.experiments.runner import AttemptResult
from langbench.reporting.summary import Observation, summarize


def test_domain_is_an_independent_report_axis_not_inferred_from_task_name() -> None:
    observations = []
    for domain in ["cs", "business"]:
        result = AttemptResult.model_validate(
            {
                "attempt": {
                    "id": domain,
                    "variant": "sample/python/plain",
                    "model": "one",
                    "repetition": 0,
                    "domain": domain,
                },
                "started_at": "2026-11-08T00:00:00Z",
                "image": "image",
                "catalog_digest": "catalog",
                "harness_digest": "harness",
                "prompt_digest": "prompt",
                "source_digest": None,
                "status": "budget_exhausted",
                "error": None,
                "turns": [],
                "tool_calls": 0,
                "implementation_seconds": 1,
                "grade": None,
                "total_tokens": None,
                "cost_usd": None,
            }
        )
        observations.append(Observation.from_result(result))
    assert {row.domain for row in observations} == {"cs", "business"}
    groups = summarize(tuple(observations))
    assert {group.group for group in groups} == {"one/cs/python/plain", "one/business/python/plain"}
    assert all(group.attempts == 1 for group in groups)
