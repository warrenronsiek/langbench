# @feature experiments
# @spec docs/features/experiments.md
"""Subscription runs declare their distinct transport and available budget controls."""

import pytest

from langbench.experiments.plan import ExperimentConfig
from langbench.providers.api import ModelConfig


def subscription_model() -> dict[str, object]:
    return {
        "provider": "codex",
        "model": "gpt-6.1-terra",
        "codex": {"version": "codex-cli 0.162.1", "sha256": "a" * 64},
    }


def test_subscription_configuration_requires_bound_runtime_and_no_api_billing() -> None:
    config = ModelConfig.model_validate(subscription_model())
    assert config.key_env is None
    assert config.pricing is None
    for field, value in (
        ("api_key_env", "OPENAI_API_KEY"),
        ("endpoint", "https://api.openai.com/v1/responses"),
        (
            "pricing",
            {
                "input_per_million": "1",
                "cached_input_per_million": "1",
                "cache_write_per_million": "1",
                "output_per_million": "1",
                "as_of": "test",
            },
        ),
    ):
        with pytest.raises(ValueError, match="Codex subscription"):
            ModelConfig.model_validate({**subscription_model(), field: value})
    unbound = subscription_model()
    unbound.pop("codex")
    with pytest.raises(ValueError, match="runtime"):
        ModelConfig.model_validate(unbound)


def test_subscription_plan_declares_unavailable_output_cap_and_separate_cohort() -> None:
    base = {"name": "subscription", "models": {"terra": subscription_model()}}
    with pytest.raises(ValueError, match="provider-default"):
        ExperimentConfig.model_validate(base)
    config = ExperimentConfig.model_validate(
        {**base, "budget": {"max_output_tokens": "provider-default"}}
    )
    assert config.budget.max_output_tokens == "provider-default"
    with pytest.raises(ValueError, match="separate"):
        ExperimentConfig.model_validate(
            {
                **base,
                "models": {
                    "terra": subscription_model(),
                    "luna": {"provider": "responses", "model": "gpt-6-luna"},
                },
                "budget": {"max_output_tokens": "provider-default"},
            }
        )
    with pytest.raises(ValueError, match="output-token"):
        ExperimentConfig.model_validate(
            {
                "name": "api",
                "models": {"luna": {"provider": "responses", "model": "gpt-6-luna"}},
                "budget": {"max_output_tokens": "provider-default"},
            }
        )
