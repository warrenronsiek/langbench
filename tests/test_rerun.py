# @feature experiments
# @spec docs/features/experiments.md
# @boundary Mocked provider and Docker boundaries keep rerun tests unbilled.
import hashlib
import importlib
import json
import sys
from collections.abc import Callable, Mapping
from pathlib import Path
from types import ModuleType
from typing import NoReturn

import httpx
import pytest

from langbench.execution.grading import CaseResult, Grade
from langbench.execution.sandbox import CommandResult
from langbench.experiments.batch import BatchControl, BatchResult, BoundAttempt
from langbench.experiments.runner import AttemptResult
from langbench.providers.access import AccessCheck
from langbench.providers.api import CodexRuntime, ModelConfig
from scripts import rerun


def test_offline_preview_preserves_complete_source_control_matrix(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def forbidden(*args: object, **kwargs: object) -> NoReturn:
        raise AssertionError("offline preview reached an external boundary")

    monkeypatch.setattr(rerun, "DockerSandbox", forbidden)
    monkeypatch.setattr(rerun, "check_access", forbidden)
    monkeypatch.setattr(rerun, "inspect_claude_cli", forbidden)
    monkeypatch.setattr(httpx, "Client", forbidden)
    assert rerun.main(["--dry-run"]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["scheduled"] == 6000
    assert len(result["arms"]) == 8
    assert sum(a["scheduled"] for a in result["arms"] if a["transport"] == "openrouter") == 4800
    assert sum(a["scheduled"] for a in result["arms"] if a["transport"] == "haiku") == 1200


def test_preview_selects_matched_source_and_feedback_smoke(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert (
        rerun.main(
            [
                "--dry-run",
                "--model",
                "deepseek3",
                "--task",
                "cs-cache",
                "--language",
                "python",
                "--repetitions",
                "1",
            ]
        )
        == 0
    )
    result = json.loads(capsys.readouterr().out)
    assert result["scheduled"] == 6
    assert {a["label"] for a in result["arms"]} == {
        "cs-existing-raw-openrouter",
        "cs-existing-checked-openrouter",
        "no-implementation-raw-openrouter",
        "no-implementation-checked-openrouter",
    }
    assert sorted(a["scheduled"] for a in result["arms"]) == [1, 1, 2, 2]


def test_unknown_selector_is_actionable_and_does_not_create_output(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert rerun.main(["--dry-run", "--model", "missing-model"]) == 2
    assert "Unknown model" in capsys.readouterr().err


def local_boundaries(monkeypatch: pytest.MonkeyPatch, usage: tuple[int, ...] = (10,)) -> None:
    class Sandbox:
        image = "sha256:" + "1" * 64

        def __init__(self, image: str, output_limit: int = 131072) -> None:
            pass

        def run(
            self, workspace: Path, command: str, stdin: str = "", timeout: float = 20
        ) -> CommandResult:
            return CommandResult(
                status="exited", exit_code=0, stdout="scripted version", stderr="", seconds=0
            )

    def access(
        models: Mapping[str, ModelConfig],
        credentials: Mapping[str, str],
        client: httpx.Client,
    ) -> tuple[AccessCheck, ...]:
        return tuple(
            AccessCheck(
                label=label,
                provider=model.provider,
                requested_model=model.model,
                checked_at="2026-12-03T00:00:00Z",
                state="ready",
            )
            for label, model in models.items()
        )

    readings = iter(usage)
    client_type = httpx.Client

    def respond(request: httpx.Request) -> httpx.Response:
        assert request.method == "GET" and request.url.path == "/api/v1/key"
        return httpx.Response(200, json={"data": {"usage": next(readings, usage[-1])}})

    def client() -> httpx.Client:
        return client_type(transport=httpx.MockTransport(respond))

    def export(source: Path, output: Path) -> None:
        assert (source / "closure.json").is_file()
        output.mkdir(parents=True)
        (output / "manifest.json").write_text('{"test_export": true}\n')

    module = ModuleType("langbench.history.dataset")
    module.__dict__["export_dataset"] = export
    monkeypatch.setitem(sys.modules, "langbench.history.dataset", module)
    monkeypatch.setattr(rerun, "DockerSandbox", Sandbox)
    monkeypatch.setattr(rerun, "check_access", access)
    monkeypatch.setattr(rerun, "grade", lambda *args: reference_grade(True))
    monkeypatch.setattr(httpx, "Client", client)
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-only-not-a-real-credential")


def scripted_batch(
    jobs: tuple[BoundAttempt, ...],
    parallelism: int,
    credentials: Mapping[str, str],
    on_result: Callable[[BoundAttempt, AttemptResult], None],
    control: BatchControl | None = None,
) -> BatchResult:
    assert control is not None
    while not control.admitting and not control.stopped:
        control.wait_for_admission()
    results = []
    for job in jobs if control.admitting else ():
        job.destination.mkdir(parents=True)
        result = AttemptResult(
            attempt=job.attempt,
            started_at="2026-12-03T00:00:00Z",
            image=job.plan.image,
            catalog_digest=job.plan.catalog_digest,
            harness_digest=job.plan.harness_digest,
            prompt_digest=hashlib.sha256(b"scripted").hexdigest(),
            source_digest=None,
            status="submission_error",
            error=None,
            turns=(),
            tool_calls=0,
            implementation_seconds=0,
            grade=None,
            total_tokens=None,
            cost_usd=None,
        )
        (job.destination / "result.json").write_text(result.model_dump_json())
        on_result(job, result)
        results.append(result)
    return BatchResult(
        results=tuple(results), stopped_reason=None, pending=len(jobs) - len(results)
    )


def test_execute_is_local_only_fresh_and_exports_without_nexus(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    local_boundaries(monkeypatch)
    monkeypatch.setattr(rerun, "run_bound_batch", scripted_batch)
    output, measurements = tmp_path / "raw", tmp_path / "data"
    args = [
        "--execute",
        "--output",
        str(output),
        "--measurements-output",
        str(measurements),
        "--model",
        "deepseek3",
        "--task",
        "cs-cache",
        "--language",
        "python",
        "--repetitions",
        "1",
        "--api-spend-limit",
        "1",
    ]
    assert rerun.main(args) == 0
    manifest = json.loads((output / "run.json").read_text())
    closure = json.loads((output / "closure.json").read_text())
    assert manifest["run_id"] and manifest["publication"] == "local"
    assert manifest["api_spend_limit"] == "1"
    assert (
        manifest["runner_sha256"] == hashlib.sha256(Path(rerun.__file__).read_bytes()).hexdigest()
    )
    assert closure["recorded"] == 6 and closure["pending"] == 0
    assert len(list(output.glob("*/plan.json"))) == 4
    assert not list(output.rglob("*.zip"))
    assert (measurements / "manifest.json").is_file()
    assert rerun.main(args) == 2
    assert "already exists" in capsys.readouterr().err


def test_api_execution_requires_explicit_positive_guard_before_docker(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    def forbidden(image: str) -> NoReturn:
        raise AssertionError("missing budget reached Docker")

    monkeypatch.setattr(rerun, "DockerSandbox", forbidden)
    assert rerun.main(["--execute", "--output", str(tmp_path / "run"), "--model", "deepseek3"]) == 2
    assert "--api-spend-limit" in capsys.readouterr().err


def test_existing_budget_monitor_stops_admission_and_still_exports(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    local_boundaries(monkeypatch, (10, 11))
    monkeypatch.setattr(rerun, "run_bound_batch", scripted_batch)
    output = tmp_path / "raw"
    assert (
        rerun.main(
            [
                "--execute",
                "--output",
                str(output),
                "--measurements-output",
                str(tmp_path / "data"),
                "--model",
                "deepseek3",
                "--task",
                "cs-cache",
                "--language",
                "python",
                "--repetitions",
                "1",
                "--api-spend-limit",
                "0.50",
            ]
        )
        == 1
    )
    closure = json.loads((output / "closure.json").read_text())
    assert closure["recorded"] == 0 and closure["pending"] == 6
    assert closure["stop"] == "spend_threshold"
    assert (tmp_path / "data/manifest.json").is_file()


def test_installed_claude_runtime_is_explicitly_frozen_and_used_for_preflight(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    local_boundaries(monkeypatch)
    monkeypatch.delenv("OPENROUTER_API_KEY")
    installed = CodexRuntime(version="9.9.9", sha256="2" * 64)
    monkeypatch.setattr(rerun, "inspect_claude_cli", lambda: (Path("/unused/claude"), installed))
    monkeypatch.setattr(rerun, "run_bound_batch", scripted_batch)

    def access(
        models: Mapping[str, ModelConfig],
        credentials: Mapping[str, str],
        client: httpx.Client,
    ) -> tuple[AccessCheck, ...]:
        assert models["haiku55"].claude_cli == installed
        return (
            AccessCheck(
                label="haiku55",
                provider="claude-cli",
                requested_model="test",
                checked_at="2026-12-03T00:00:00Z",
                state="ready",
            ),
        )

    monkeypatch.setattr(rerun, "check_access", access)
    output = tmp_path / "raw"
    assert (
        rerun.main(
            [
                "--execute",
                "--output",
                str(output),
                "--measurements-output",
                str(tmp_path / "data"),
                "--model",
                "haiku55",
                "--task",
                "cs-cache",
                "--language",
                "python",
                "--repetitions",
                "1",
                "--claude-runtime",
                "installed",
            ]
        )
        == 0
    )
    manifest = json.loads((output / "run.json").read_text())
    assert manifest["historical_instruments"]["haiku55"]["claude_cli"]["version"] == "2.1.319"
    plans = [json.loads(p.read_text()) for p in output.glob("*/plan.json")]
    assert len(plans) == 4
    assert all(p["config"]["models"]["haiku55"]["claude_cli"]["version"] == "9.9.9" for p in plans)
    assert all(manifest["run_id"] in p["config"]["name"] for p in plans)


def test_batch_failure_retains_closure_and_exports_safe_measurements(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    local_boundaries(monkeypatch)

    def fail(*args: object, **kwargs: object) -> NoReturn:
        raise RuntimeError("must not copy candidate text into compact closure")

    monkeypatch.setattr(rerun, "run_bound_batch", fail)
    output = tmp_path / "raw"
    assert (
        rerun.main(
            [
                "--execute",
                "--output",
                str(output),
                "--measurements-output",
                str(tmp_path / "data"),
                "--model",
                "deepseek3",
                "--task",
                "cs-cache",
                "--language",
                "python",
                "--repetitions",
                "1",
                "--api-spend-limit",
                "1",
            ]
        )
        == 2
    )
    closure = json.loads((output / "closure.json").read_text())
    assert closure["failure_type"] == "RuntimeError" and closure["state"] == "failed"
    assert "must not copy candidate" not in (output / "closure.json").read_text()
    assert (tmp_path / "data/manifest.json").is_file()


def test_historical_config_preview_preserves_its_interaction_and_budget(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    def forbidden(*args: object, **kwargs: object) -> NoReturn:
        raise AssertionError("historical offline preview touched an external boundary")

    monkeypatch.setattr(rerun, "DockerSandbox", forbidden)
    monkeypatch.setattr(httpx, "Client", forbidden)
    assert (
        rerun.main(
            [
                "--dry-run",
                "--config",
                "experiments/control-v14-demand-screen/config.toml",
                "--catalog",
                "catalogs/cardinality-v14",
            ]
        )
        == 0
    )
    result = json.loads(capsys.readouterr().out)
    assert result["scheduled"] == 3 and len(result["arms"]) == 1
    arm = result["arms"][0]
    assert arm["interaction"] == "agentic-shell" and arm["budget"]["max_turns"] == 60


def reference_grade(passed: bool) -> Grade:
    command = CommandResult(status="exited", exit_code=0, stdout="", stderr="", seconds=0)
    return Grade(
        build=command,
        execution=command,
        protocol_error=None,
        cases=(
            CaseResult(
                id="check",
                kind="feature",
                requirement="test",
                expected="yes",
                actual="yes" if passed else "no",
                passed=passed,
            ),
        ),
    )


def test_reference_validation_precedes_paid_execution_and_exports_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    local_boundaries(monkeypatch)
    monkeypatch.setattr(rerun, "grade", lambda *args: reference_grade(False))

    def forbidden(*args: object, **kwargs: object) -> NoReturn:
        raise AssertionError("failed reference gate admitted a model")

    monkeypatch.setattr(rerun, "run_bound_batch", forbidden)
    monkeypatch.setattr(rerun, "check_access", forbidden)
    output = tmp_path / "raw"
    assert (
        rerun.main(
            [
                "--execute",
                "--output",
                str(output),
                "--measurements-output",
                str(tmp_path / "data"),
                "--model",
                "deepseek3",
                "--task",
                "cs-cache",
                "--language",
                "python",
                "--repetitions",
                "1",
                "--api-spend-limit",
                "1",
            ]
        )
        == 2
    )
    assert json.loads((output / "closure.json").read_text())["recorded"] == 0
    assert not json.loads((output / "reference-validation.json").read_text())["passed"]
    assert (tmp_path / "data/manifest.json").is_file()


def test_validate_only_checks_unique_references_without_credentials_or_cli(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    local_boundaries(monkeypatch)
    monkeypatch.delenv("OPENROUTER_API_KEY")
    visited: list[str] = []

    def check(
        catalog: object, variant: object, source: str, sandbox: object, seconds: float
    ) -> Grade:
        visited.append(source)
        return reference_grade(True)

    def forbidden(*args: object, **kwargs: object) -> NoReturn:
        raise AssertionError("validate-only attempted a provider or native CLI")

    monkeypatch.setattr(rerun, "grade", check)
    monkeypatch.setattr(rerun, "check_access", forbidden)
    monkeypatch.setattr(rerun, "inspect_claude_cli", forbidden)
    monkeypatch.setattr(rerun, "runtime_identity", forbidden)
    monkeypatch.setattr(httpx, "Client", forbidden)
    output = tmp_path / "validation"
    assert (
        rerun.main(
            [
                "--validate-only",
                "--output",
                str(output),
                "--task",
                "cs-cache",
                "--language",
                "python",
                "--repetitions",
                "1",
            ]
        )
        == 0
    )
    proof = json.loads((output / "reference-validation.json").read_text())
    assert proof["passed"] and len(proof["references"]) == 3 and len(visited) == 3
    assert not list(output.rglob("result.json"))


def test_scripted_run_integrates_with_real_compact_exporter(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    dataset = importlib.import_module("langbench.history.dataset")
    local_boundaries(monkeypatch)
    monkeypatch.setitem(sys.modules, "langbench.history.dataset", dataset)
    monkeypatch.setattr(rerun, "run_bound_batch", scripted_batch)
    output, measurements = tmp_path / "raw", tmp_path / "data"
    assert (
        rerun.main(
            [
                "--execute",
                "--output",
                str(output),
                "--measurements-output",
                str(measurements),
                "--model",
                "deepseek3",
                "--task",
                "cs-cache",
                "--language",
                "python",
                "--repetitions",
                "1",
                "--api-spend-limit",
                "1",
            ]
        )
        == 0
    )
    manifest = json.loads((measurements / "manifest.json").read_text())
    assert manifest["counts"]["attempt_versions"] == 6
    assert manifest["counts"]["plans"] == 4
    assert manifest["counts"]["planned_slots"] == 6
    assert manifest["table_rows"]["runs"] == 1 and manifest["table_rows"]["closures"] == 1
    shard = next(item for item in manifest["files"] if item["table"] == "runs")
    saved_run = json.loads((measurements / shard["path"]).read_text().splitlines()[0])
    assert saved_run["api_spend_limit"] == "1" and saved_run["runner_sha256"]
    assert "measurements" not in saved_run and "catalog" not in saved_run
    assert all(
        "test-only-not-a-real-credential" not in p.read_text()
        for p in measurements.rglob("*.jsonl")
    )


def test_raw_runtime_output_cannot_enter_git_eligible_project_data(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(rerun, "PROJECT", tmp_path)
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-only-not-a-real-credential")

    def forbidden(*args: object, **kwargs: object) -> NoReturn:
        raise AssertionError("unsafe raw path reached Docker")

    monkeypatch.setattr(rerun, "DockerSandbox", forbidden)
    assert (
        rerun.main(
            [
                "--execute",
                "--output",
                str(tmp_path / "data/unsafe-raw"),
                "--model",
                "deepseek3",
                "--api-spend-limit",
                "1",
            ]
        )
        == 2
    )
    assert "ignored results" in capsys.readouterr().err
    assert not (tmp_path / "data").exists()
