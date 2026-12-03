# @feature providers
# @spec docs/features/providers.md
from pathlib import Path

import httpx
import pytest

from langbench.providers.api import ModelConfig, Purpose
from langbench.providers.session import create_session


def test_factory_passes_explicit_trace_destination_without_exposing_it_to_models(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from langbench.providers import session

    paths: list[Path | None] = []

    def capture(
        config: ModelConfig,
        key: str,
        client: httpx.Client,
        purpose: Purpose,
        trace_path: Path | None = None,
    ) -> object:
        paths.append(trace_path)
        return object()

    monkeypatch.setattr(session, "ProviderSession", capture)
    with httpx.Client() as client:
        create_session(
            ModelConfig(provider="responses", model="one"),
            "secret",
            client,
            trace_path=tmp_path / "provider.json",
        )
    assert paths == [tmp_path / "provider.json"]
