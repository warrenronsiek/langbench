# @feature providers
# @spec docs/features/providers.md
# @entrypoint check_access
# @boundary Read-only model metadata; headers and remote error bodies are never retained.
from collections.abc import Mapping
from datetime import UTC, datetime
from typing import Literal
from urllib.parse import quote

import httpx
from pydantic import BaseModel, ValidationError

from langbench.catalog.models import Record
from langbench.providers.api import ModelConfig, ProviderError, Purpose


class AccessCheck(Record):
    label: str
    provider: str
    requested_model: str
    checked_at: str
    state: Literal[
        "ready",
        "credentials_missing",
        "access_denied",
        "model_unavailable",
        "rate_limited",
        "provider_error",
        "transport_error",
    ]
    status_code: int | None = None
    resolved_model: str | None = None


class ModelMetadata(BaseModel):
    id: str


class OpenRouterModelMetadata(BaseModel):
    data: ModelMetadata


def _codex_access(config: ModelConfig) -> None:
    from langbench.providers.codex import CodexSession

    session = CodexSession(config)
    try:
        session.preflight()
    finally:
        session.close()


def _claude_cli_access(config: ModelConfig) -> None:
    from langbench.providers.claude_cli import ClaudeCliSession

    session = ClaudeCliSession(config, Purpose.EDIT_WORKSPACE)
    try:
        session.preflight()
    finally:
        session.close()


def check_access(
    models: Mapping[str, ModelConfig],
    credentials: Mapping[str, str],
    client: httpx.Client,
) -> tuple[AccessCheck, ...]:
    """Check authentication and model metadata without generating/billing a model response."""
    checks: list[AccessCheck] = []
    for label, config in sorted(models.items()):
        checked_at = datetime.now(UTC).isoformat()
        if config.provider in ("codex", "claude-cli"):
            preflight = _codex_access if config.provider == "codex" else _claude_cli_access
            try:
                preflight(config)
                managed_state: Literal["ready", "provider_error"] = "ready"
            except ProviderError:
                managed_state = "provider_error"
            checks.append(
                AccessCheck(
                    label=label,
                    provider=config.provider,
                    requested_model=config.model,
                    checked_at=checked_at,
                    state=managed_state,
                )
            )
            continue
        key = credentials.get(config.key_env) if config.key_env is not None else None
        state: Literal[
            "ready",
            "credentials_missing",
            "access_denied",
            "model_unavailable",
            "rate_limited",
            "provider_error",
            "transport_error",
        ] = "credentials_missing"
        status = None
        resolved = None
        if key:
            responses = config.provider == "responses"
            endpoint = config.endpoint or (
                "https://api.openai.com/v1/responses"
                if responses
                else "https://api.anthropic.com/v1/messages"
            )
            url = httpx.URL(endpoint)
            url = url.copy_with(
                path=url.path.rsplit("/", 1)[0]
                + "/models/"
                + quote(config.model, safe="/" if config.openrouter is not None else "")
                + ("/endpoints" if config.openrouter is not None else ""),
                query=None,
                fragment=None,
            )
            headers = (
                {"Authorization": "Bearer " + key}
                if responses
                else {
                    "x-api-key": key,
                    "anthropic-version": "2023-06-01",
                }
            )
            try:
                response = client.get(url, headers=headers, timeout=15)
                status = response.status_code
                state = (
                    "access_denied"
                    if status in (401, 403)
                    else "model_unavailable"
                    if status == 404
                    else "rate_limited"
                    if status == 429
                    else "provider_error"
                )
                if status == 200:
                    try:
                        resolved = (
                            OpenRouterModelMetadata.model_validate_json(response.content).data.id
                            if config.openrouter is not None
                            else ModelMetadata.model_validate_json(response.content).id
                        )
                        state = "ready"
                    except ValidationError:
                        state = "provider_error"
            except httpx.HTTPError:
                state = "transport_error"
        checks.append(
            AccessCheck(
                label=label,
                provider=config.provider,
                requested_model=config.model,
                checked_at=checked_at,
                state=state,
                status_code=status,
                resolved_model=resolved,
            )
        )
    return tuple(checks)
