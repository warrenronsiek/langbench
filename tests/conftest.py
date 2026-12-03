# @feature architecture-tooling
# @spec docs/features/architecture-tooling.md
# @boundary Test guards wrap the open subprocess/HTTP call signatures; no domain data uses Any.
"""Tests cannot spend provider credentials or write the developer's Nexus history."""

import shlex
import subprocess
from collections.abc import Iterator, Sequence
from pathlib import Path
from typing import Any

import httpx
import pytest


@pytest.fixture(autouse=True)
def isolate_external_services(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("CODEX_API_KEY", raising=False)
    monkeypatch.delenv("CODEX_ACCESS_TOKEN", raising=False)
    original_run = subprocess.run
    original_popen = subprocess.Popen
    original_send = httpx.Client.send

    def guarded_run(
        args: str | Sequence[str],
        **kwargs: Any,
    ) -> subprocess.CompletedProcess[Any]:
        command = shlex.split(args) if isinstance(args, str) else args
        if command and (
            Path(command[0]).name == "codex" or Path(command[0]).name.startswith("codex-")
        ):
            raise AssertionError("Tests must mock Codex; the saved login is not test transport")
        if command and Path(command[0]).name == "nexus":
            raise AssertionError("Tests must mock Nexus; live eval history is not a test database")
        return original_run(args, **kwargs)

    def guarded_popen(
        args: str | Sequence[str],
        *positional: Any,
        **kwargs: Any,
    ) -> subprocess.Popen[Any]:
        command = shlex.split(args) if isinstance(args, str) else args
        if command and (
            Path(command[0]).name == "codex" or Path(command[0]).name.startswith("codex-")
        ):
            raise AssertionError("Tests must mock Codex; the saved login is not test transport")
        return original_popen(args, *positional, **kwargs)

    def guarded_send(
        client: httpx.Client,
        request: httpx.Request,
        *args: Any,
        **kwargs: Any,
    ) -> httpx.Response:
        if not isinstance(client._transport, httpx.MockTransport):
            raise AssertionError("Tests must use MockTransport for provider HTTP requests")
        return original_send(client, request, *args, **kwargs)

    monkeypatch.setattr(subprocess, "run", guarded_run)
    monkeypatch.setattr(subprocess, "Popen", guarded_popen)
    monkeypatch.setattr(httpx.Client, "send", guarded_send)
    yield
