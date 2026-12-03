# @feature execution
# @spec docs/features/execution.md
"""A prospective output budget is explicit, frozen and shared by all grading."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from langbench.catalog.store import Catalog
from langbench.execution.sandbox import DockerSandbox
from langbench.experiments.plan import Budget, ExperimentConfig, freeze


def test_output_budget_preserves_default_and_is_frozen() -> None:
    assert Budget().runtime_output_bytes == 131072
    assert Budget(runtime_output_bytes=1048576).runtime_output_bytes == 1048576
    for invalid in (0, -1, 1048577):
        with pytest.raises(ValidationError):
            Budget(runtime_output_bytes=invalid)
    config = ExperimentConfig.model_validate(
        {
            "name": "output-budget",
            "models": {"probe": {"provider": "responses", "model": "test"}},
            "variants": ["ledger/python/descriptive"],
            "repetitions": 1,
            "budget": {"runtime_output_bytes": 1048576},
        }
    )
    plan = freeze(config, Catalog(Path("tasks")), "sha256:test")
    assert plan.config.budget.runtime_output_bytes == 1048576
    default = config.model_copy(update={"budget": Budget()})
    assert freeze(default, Catalog(Path("tasks")), "sha256:test") != plan


def test_fixture_verification_accepts_explicit_output_budget(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from langbench import cli

    limits: list[int] = []

    def sandbox(image: str, output_limit: int) -> DockerSandbox:
        assert image == "sha256:probe"
        limits.append(output_limit)
        raise RuntimeError("verified constructor boundary; no Docker call")

    monkeypatch.setattr(cli, "DockerSandbox", sandbox)
    assert (
        cli.main(
            [
                "verify",
                "--image",
                "sha256:probe",
                "--runtime-output-bytes",
                "1048576",
                "--output",
                str(tmp_path / "verification.json"),
            ]
        )
        == 1
    )
    assert limits == [1048576]


@pytest.mark.integration
def test_docker_explicit_output_budget_captures_above_old_limit(tmp_path: Path) -> None:
    # This exact ASCII stream exceeds the previous cap while remaining below1MiB.
    command = "python3 -c 'import sys; sys.stdout.write(\"x\" * 150000)'"
    default = DockerSandbox("langbench-runtime:pilot")
    old = default.run(tmp_path, command)
    assert old.status == "output_limit"
    assert len(old.stdout.encode()) + len(old.stderr.encode()) == 131072
    larger = DockerSandbox("langbench-runtime:pilot", output_limit=1048576)
    full = larger.run(tmp_path, command)
    assert full.status == "exited" and full.exit_code == 0
    assert full.stdout == "x" * 150000 and full.stderr == ""
    for invalid in (0, -1, 1048577):
        with pytest.raises(ValueError, match="output_limit"):
            DockerSandbox("langbench-runtime:pilot", output_limit=invalid)
