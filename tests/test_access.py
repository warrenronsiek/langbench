# @feature providers
# @spec docs/features/providers.md
# @boundary Mock model-access HTTP responses; never uses real credentials.
import os

import httpx
import pytest


def test_access_preflight_reports_auth_rejection_without_exposing_key() -> None:
    from langbench.providers.access import check_access
    from langbench.providers.api import ModelConfig

    requests: list[httpx.Request] = []

    def handle(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(401, text="opaque-credential echoed")

    with httpx.Client(transport=httpx.MockTransport(handle)) as client:
        checks = check_access(
            {"terra": ModelConfig(provider="responses", model="gpt-6.1-terra")},
            {"OPENAI_API_KEY": "opaque-credential"},
            client,
        )
    assert checks[0].state == "access_denied"
    assert checks[0].status_code == 401
    assert requests[0].method == "GET"
    assert str(requests[0].url) == "https://api.openai.com/v1/models/gpt-6.1-terra"
    assert "opaque-credential" not in checks[0].model_dump_json()


def test_access_preflight_covers_missing_credentials_and_successful_model_resolution() -> None:
    from langbench.providers.access import check_access
    from langbench.providers.api import ModelConfig

    with httpx.Client(
        transport=httpx.MockTransport(
            lambda request: httpx.Response(
                200,
                json={"id": "served-model-id"},
            )
        )
    ) as client:
        checks = check_access(
            {
                "luna": ModelConfig(provider="responses", model="gpt-6-luna"),
                "haiku": ModelConfig(provider="anthropic", model="claude-haiku-5-5"),
            },
            {"OPENAI_API_KEY": "fake"},
            client,
        )
    assert checks[0].state == "credentials_missing"
    assert checks[1].state == "ready"
    assert checks[1].resolved_model == "served-model-id"


def test_subscription_preflight_uses_managed_auth_without_api_credentials(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from langbench.providers import access
    from langbench.providers.api import ModelConfig, ProviderError

    configured = ModelConfig.model_validate(
        {
            "provider": "codex",
            "model": "gpt-6.1-terra",
            "codex": {"version": "test", "sha256": "a" * 64},
        }
    )
    observed: list[str] = []

    def ready(config: ModelConfig) -> None:
        observed.append(config.model)

    monkeypatch.setattr(access, "_codex_access", ready)
    with httpx.Client(
        transport=httpx.MockTransport(lambda request: pytest.fail("API request"))
    ) as c:
        checks = access.check_access({"terra": configured}, {}, c)
        assert checks[0].state == "ready"
        assert checks[0].status_code is None
        assert observed == [configured.model]

        def unavailable(config: ModelConfig) -> None:
            raise ProviderError("managed auth unavailable")

        monkeypatch.setattr(access, "_codex_access", unavailable)
        checks = access.check_access({"terra": configured}, {}, c)
        assert checks[0].state == "provider_error"


def test_openrouter_access_decodes_nested_model_metadata(monkeypatch: pytest.MonkeyPatch) -> None:
    from langbench.providers.access import check_access
    from langbench.providers.api import ModelConfig

    monkeypatch.setenv("OPENROUTER_API_KEY", "secret")
    config = ModelConfig.model_validate(
        {
            "provider": "responses",
            "model": "meta-llama/llama-3.1-8b-instruct",
            "endpoint": "https://openrouter.ai/api/v1/responses",
            "openrouter": {"only": ["coreweave/bf16"]},
        }
    )

    def respond(request: httpx.Request) -> httpx.Response:
        assert str(request.url).endswith("/models/" + config.model + "/endpoints")
        return httpx.Response(200, json={"data": {"id": config.model}})

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        checks = check_access({"llama": config}, dict(os.environ), client)
    assert checks[0].state == "ready"
    assert checks[0].resolved_model == config.model
