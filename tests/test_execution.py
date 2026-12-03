# @feature execution
# @spec docs/features/execution.md
from pathlib import Path

import pytest

from langbench.catalog.store import Catalog


def test_submission_boundary_rejects_symlink_and_oversized_source(tmp_path: Path) -> None:
    from langbench.execution.grading import read_submission

    source = tmp_path / "solution.py"
    secret = tmp_path / "secret"
    secret.write_text("private")
    source.symlink_to(secret)
    with pytest.raises(ValueError, match="regular"):
        read_submission(source)
    source.unlink()
    source.write_bytes(b"x" * 262145)
    with pytest.raises(ValueError, match="large"):
        read_submission(source)


@pytest.mark.integration
def test_docker_blocks_host_and_network_and_bounds_execution(tmp_path: Path) -> None:
    from langbench.execution.sandbox import DockerSandbox

    sandbox = DockerSandbox("langbench-runtime:pilot")
    assert sandbox.image.startswith("sha256:")
    result = sandbox.run(tmp_path, "id -u; test ! -e /host; test ! -S /var/run/docker.sock")
    assert result.exit_code == 0
    assert result.stdout.splitlines()[0] != "0"
    result = sandbox.run(tmp_path, "sleep 20", timeout=1)
    assert result.status == "timeout"
    result = sandbox.run(tmp_path, "yes", timeout=5)
    assert result.status == "output_limit"
    assert len(result.stdout) <= 131072
    assert result.seconds < 8
    result = sandbox.run(
        tmp_path,
        "python3 -c 'import socket; socket.create_connection((\"1.1.1.1\", 443), 1)'",
    )
    assert result.exit_code != 0


@pytest.mark.integration
def test_all_references_pass_and_starters_fail_only_new_behavior(tmp_path: Path) -> None:
    from langbench.execution.grading import grade
    from langbench.execution.sandbox import DockerSandbox

    catalog = Catalog(Path("tasks"))
    sandbox = DockerSandbox("langbench-runtime:pilot")
    for variant in catalog.variants():
        gold = grade(catalog, variant, catalog.reference(variant), sandbox)
        assert gold.success, (variant.id, gold)
        starter = (catalog.directory(variant) / "starter" / variant.source).read_text()
        baseline = grade(catalog, variant, starter, sandbox)
        assert not baseline.success, variant.id
        assert baseline.build.exit_code == 0, (variant.id, baseline.build)
        assert baseline.execution is not None and baseline.execution.exit_code == 0
        assert all(case.passed for case in baseline.cases if case.kind == "regression")
        assert any(not case.passed for case in baseline.cases if case.kind == "feature")


def test_docker_startup_timeout_is_an_infrastructure_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import subprocess

    from langbench.execution import sandbox

    def inspect_timeout(*args: object, **kwargs: object) -> None:
        raise subprocess.TimeoutExpired(cmd="docker image inspect", timeout=15)

    monkeypatch.setattr(subprocess, "run", inspect_timeout)
    with pytest.raises(RuntimeError, match="Docker runtime unavailable"):
        sandbox.DockerSandbox("sha256:mock")
