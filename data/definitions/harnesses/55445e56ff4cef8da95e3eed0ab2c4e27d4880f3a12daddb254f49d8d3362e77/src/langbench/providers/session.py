# @feature providers
# @spec docs/features/providers.md
# @entrypoint create_session
# @entrypoint resume_session
# @boundary Transport traces preserve opaque API/RPC JSON alongside typed decoded turns.
"""Select the configured transport while sharing explicit turn and cleanup operations."""

from pathlib import Path
from threading import Event, Lock
from typing import Protocol

import httpx
from pydantic import JsonValue

from langbench.providers.api import (
    ModelConfig,
    ProviderResumeState,
    ProviderSession,
    Purpose,
    ToolResult,
    Turn,
)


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


class SessionGroup:
    """Close recovering attempts together before waiting for their worker threads."""

    def __init__(self) -> None:
        self._lock = Lock()
        self._cancelled = Event()
        self._sessions: dict[int, Session] = {}

    def add(self, session: Session) -> None:
        with self._lock:
            self._sessions[id(session)] = session
        if self._cancelled.is_set():
            session.close()

    def remove(self, session: Session) -> None:
        with self._lock:
            self._sessions.pop(id(session), None)

    def cancel(self) -> None:
        self._cancelled.set()
        with self._lock:
            sessions = tuple(self._sessions.values())
        for session in sessions:
            session.close()


def create_session(
    config: ModelConfig,
    api_key: str,
    client: httpx.Client,
    purpose: Purpose = Purpose.IMPLEMENT,
    trace_path: Path | None = None,
    resume: ProviderResumeState | None = None,
) -> Session:
    if resume is not None:
        return resume_session(config, api_key, client, purpose, resume, trace_path)
    if config.provider == "codex":
        from langbench.providers.codex import CodexSession

        return CodexSession(config, purpose)
    if config.provider == "claude-cli":
        from langbench.providers.claude_cli import ClaudeCliSession

        return ClaudeCliSession(config, purpose, trace_path=trace_path)
    if trace_path is not None:
        return ProviderSession(config, api_key, client, purpose, trace_path=trace_path)
    return ProviderSession(config, api_key, client, purpose)


def resume_session(
    config: ModelConfig,
    api_key: str,
    client: httpx.Client,
    purpose: Purpose,
    state: ProviderResumeState,
    trace_path: Path | None = None,
) -> Session:
    """Restore a ready request and raw evidence prefix without accepting previous responses."""
    return ProviderSession(config, api_key, client, purpose, trace_path=trace_path, resume=state)
