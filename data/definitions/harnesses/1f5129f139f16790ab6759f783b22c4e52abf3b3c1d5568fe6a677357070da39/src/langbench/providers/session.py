# @feature providers
# @spec docs/features/providers.md
# @entrypoint create_session
# @boundary Transport traces preserve opaque API/RPC JSON alongside typed decoded turns.
"""Select the configured transport while sharing explicit turn and cleanup operations."""

from typing import Protocol

import httpx
from pydantic import JsonValue

from langbench.providers.api import ModelConfig, ProviderSession, Purpose, ToolResult, Turn


class Session(Protocol):
    trace: list[JsonValue]

    def turn(
        self,
        prompt: str,
        results: tuple[ToolResult, ...],
        max_output: int | None,
        timeout: float,
    ) -> Turn: ...

    def close(self) -> None: ...


def create_session(
    config: ModelConfig,
    api_key: str,
    client: httpx.Client,
    purpose: Purpose = Purpose.IMPLEMENT,
) -> Session:
    if config.provider == "codex":
        from langbench.providers.codex import CodexSession

        return CodexSession(config, purpose)
    return ProviderSession(config, api_key, client, purpose)
