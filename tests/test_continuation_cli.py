# @feature architecture-tooling
# @spec docs/features/architecture-tooling.md
"""Continuation selection is validated before authentication, recording or calls."""

from pathlib import Path

import pytest


def test_missing_continuation_manifest_stops_before_any_access_check(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    from langbench import cli
    from langbench.catalog.store import Catalog
    from langbench.experiments.plan import ExperimentConfig, freeze

    config = ExperimentConfig.model_validate(
        {
            "name": "continuation-cli",
            "models": {"probe": {"provider": "responses", "model": "real-id"}},
            "variants": ["ledger/python/descriptive"],
            "repetitions": 1,
        }
    )
    plan = freeze(config, Catalog(Path("tasks")), "sha256:test")
    plan_path = tmp_path / "plan.json"
    plan_path.write_text(plan.model_dump_json())
    missing = tmp_path / "missing-continuation.json"

    def forbidden(*args: object, **kwargs: object) -> None:
        raise AssertionError("invalid continuation must not reach access or paid work")

    monkeypatch.setattr(cli, "_access", forbidden)
    monkeypatch.setattr(cli, "register_plan", forbidden)
    monkeypatch.setattr(cli, "run_batch", forbidden)
    output = tmp_path / "attempts"
    assert (
        cli.main(
            [
                "run",
                str(plan_path),
                "--output",
                str(output),
                "--continuation",
                str(missing),
            ]
        )
        == 1
    )
    assert "missing-continuation.json" in capsys.readouterr().err
    assert not output.exists()
