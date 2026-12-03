# @feature experiments
# @spec docs/features/experiments.md
from pathlib import Path

import pytest


def test_resume_skips_valid_failed_attempts_without_retrying_and_refuses_partial_directories(
    tmp_path: Path,
) -> None:
    from langbench.catalog.store import Catalog
    from langbench.cli import pending_attempts
    from langbench.experiments.plan import ExperimentConfig, freeze
    from langbench.experiments.runner import AttemptResult

    plan = freeze(
        ExperimentConfig.model_validate(
            {
                "name": "resume-test",
                "models": {"probe": {"provider": "responses", "model": "test"}},
                "variants": ["ledger/python/descriptive"],
                "repetitions": 2,
            }
        ),
        Catalog(Path("tasks")),
        "sha256:test",
    )
    first = plan.attempts[0]
    directory = tmp_path / first.id
    directory.mkdir()
    result = AttemptResult(
        attempt=first,
        started_at="2026-10-31T00:00:00Z",
        image=plan.image,
        catalog_digest=plan.catalog_digest,
        harness_digest=plan.harness_digest,
        prompt_digest="test",
        source_digest=None,
        status="provider_error",
        error="HTTP 429",
        turns=(),
        tool_calls=0,
        implementation_seconds=1,
        grade=None,
        total_tokens=None,
        cost_usd=None,
    )
    (directory / "result.json").write_text(result.model_dump_json())
    assert pending_attempts(plan, tmp_path, "resume") == (plan.attempts[1],)
    with pytest.raises(ValueError, match="already exists"):
        pending_attempts(plan, tmp_path, "reject")
    (tmp_path / plan.attempts[1].id).mkdir()
    with pytest.raises(ValueError, match="incomplete"):
        pending_attempts(plan, tmp_path, "resume")
