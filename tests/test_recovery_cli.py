# @feature architecture-tooling
# @spec docs/features/architecture-tooling.md
from pathlib import Path
from typing import NoReturn

import pytest

from langbench.catalog.store import Catalog
from langbench.experiments.plan import ExperimentConfig, freeze
from langbench.providers.api import ModelConfig


def test_paused_provider_directory_is_pending_and_cannot_restart_a_paid_conversation(
    tmp_path: Path,
) -> None:
    from langbench.cli import pending_attempts

    catalog = Catalog(Path("tasks"))
    plan = freeze(
        ExperimentConfig(
            name="pause",
            models={"one": ModelConfig(provider="responses", model="one")},
            variants=(catalog.variants()[0].id,),
            repetitions=1,
        ),
        catalog,
        "sha256:fake",
    )
    folder = tmp_path / plan.attempts[0].id
    folder.mkdir()
    (folder / "pending-state.json").write_text('{"state":"provider_blocked"}')
    with pytest.raises(ValueError, match="provider recovery is paused.*pending-state.json"):
        pending_attempts(plan, tmp_path, "resume")
    assert not (folder / "result.json").exists()


def test_cli_interrupt_returns_130_after_batch_cleanup_instead_of_traceback(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from langbench import cli

    def interrupt(path: Path) -> NoReturn:
        raise KeyboardInterrupt

    monkeypatch.setattr(cli, "Catalog", interrupt)
    try:
        status = cli.main(["catalog"])
    except KeyboardInterrupt:
        pytest.fail("CLI propagated interruption rather than reporting paused execution")
    assert status == 130
    assert "interrupted" in capsys.readouterr().err
