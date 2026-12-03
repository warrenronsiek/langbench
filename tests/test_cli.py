# @feature architecture-tooling
# @spec docs/features/architecture-tooling.md
from pathlib import Path

import pytest


def test_catalog_cli_and_missing_plan_are_actionable(capsys: pytest.CaptureFixture[str]) -> None:
    from langbench.cli import main

    assert main(["catalog"]) == 0
    captured = capsys.readouterr()
    assert "80 variants" in captured.out
    assert "ledger/python/descriptive" in captured.out
    assert main(["report", "missing-plan.json", "results/missing"]) == 1
    assert "missing-plan.json" in capsys.readouterr().err


def test_report_distinguishes_pending_attempts(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    from langbench.catalog.store import Catalog
    from langbench.cli import main
    from langbench.experiments.plan import ExperimentConfig, freeze

    config = ExperimentConfig.model_validate(
        {
            "name": "test",
            "models": {"probe": {"provider": "responses", "model": "test"}},
            "repetitions": 1,
        }
    )
    plan = freeze(config, Catalog(Path("tasks")), "sha256:test")
    plan_path = tmp_path / "plan.json"
    plan_path.write_text(plan.model_dump_json())
    assert main(["report", str(plan_path), str(tmp_path / "attempts")]) == 0
    assert "Planned: 80 | recorded: 0 | pending: 80" in capsys.readouterr().out


def test_auth_preflight_stops_before_any_attempt_or_nexus_write(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import httpx

    from langbench import cli
    from langbench.catalog.store import Catalog
    from langbench.experiments.plan import ExperimentConfig, freeze

    config = ExperimentConfig.model_validate(
        {
            "name": "test",
            "models": {"probe": {"provider": "responses", "model": "real-id"}},
            "variants": ["ledger/python/descriptive"],
            "repetitions": 1,
        }
    )
    plan = freeze(config, Catalog(Path("tasks")), "sha256:mock")
    path = tmp_path / "plan.json"
    path.write_text(plan.model_dump_json())
    output = tmp_path / "results"
    client = httpx.Client(transport=httpx.MockTransport(lambda _: httpx.Response(401)))
    monkeypatch.setattr(httpx, "Client", lambda: client)
    monkeypatch.setenv("OPENAI_API_KEY", "fake-not-valid")
    assert cli.main(["run", str(path), "--output", str(output)]) == 1
    assert not any(output.glob("*/result.json"))
    assert not (output / "_definition").exists()
    assert "access_denied" in (output / "preflight.json").read_text()


def test_template_model_is_rejected_before_credentials_or_paid_calls(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from langbench.catalog.store import Catalog
    from langbench.cli import main
    from langbench.experiments.plan import ExperimentConfig, freeze

    # Never depend on the developer shell having no credentials.
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

    config = ExperimentConfig.model_validate(
        {
            "name": "test",
            "models": {"probe": {"provider": "responses", "model": "SET_EXACT_MODEL_ID"}},
            "repetitions": 1,
        }
    )
    plan = freeze(config, Catalog(Path("tasks")), "sha256:test")
    path = tmp_path / "plan.json"
    path.write_text(plan.model_dump_json())
    assert main(["run", str(path), "--output", str(tmp_path / "attempts")]) == 1
    assert "template model" in capsys.readouterr().err
    assert not (tmp_path / "attempts").exists()
