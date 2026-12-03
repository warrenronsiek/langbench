# @feature experiments
# @spec docs/features/experiments.md
# @boundary Mock API messages and stored experiment JSON are external formats.
import json
from pathlib import Path

import httpx
import pytest

from langbench.catalog.store import Catalog


def test_matrix_is_reproducible_complete_and_detects_catalog_drift(tmp_path: Path) -> None:
    from langbench.experiments.plan import ExperimentConfig, freeze, validate_plan

    config = ExperimentConfig.model_validate(
        {
            "name": "pilot",
            "models": {"probe": {"provider": "responses", "model": "exact-id"}},
            "repetitions": 3,
            "seed": 42,
        }
    )
    catalog = Catalog(Path("tasks"))
    first = freeze(config, catalog, "sha256:test")
    second = freeze(config, catalog, "sha256:test")
    assert first == second
    assert len(first.attempts) == len(catalog.variants()) * 3
    assert len({attempt.id for attempt in first.attempts}) == len(first.attempts)
    assert first.attempts[0].variant != catalog.variants()[0].id
    validate_plan(first, catalog)
    broken = first.model_copy(update={"catalog_digest": "changed"})
    with pytest.raises(ValueError, match="catalog changed"):
        validate_plan(broken, catalog)


@pytest.mark.parametrize(
    "definition",
    ["uv.lock", "pyproject.toml", "containers/Dockerfile", "containers/Dockerfile.java"],
)
def test_frozen_plan_rejects_runtime_and_dependency_definition_drift(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, definition: str
) -> None:
    from langbench.experiments import plan

    project = tmp_path / "project"
    source = project / "src/langbench/experiments/plan.py"
    source.parent.mkdir(parents=True)
    source.write_text("# saved source\n")
    for filename in (
        "uv.lock",
        "pyproject.toml",
        "containers/Dockerfile",
        "containers/Dockerfile.java",
        "README.md",
    ):
        path = project / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("original\n")
    monkeypatch.setattr(plan, "__file__", str(source))
    catalog = Catalog(Path("tasks"))
    config = plan.ExperimentConfig.model_validate(
        {
            "name": "reproducibility",
            "models": {"probe": {"provider": "responses", "model": "test"}},
            "variants": ["ledger/python/descriptive"],
            "repetitions": 1,
        }
    )
    frozen = plan.freeze(config, catalog, "sha256:test")
    (project / "README.md").write_text("a mutable research report\n")
    plan.validate_plan(frozen, catalog)
    (project / definition).write_text("changed runtime or dependency definition\n")
    with pytest.raises(ValueError, match="harness or plan changed"):
        plan.validate_plan(frozen, catalog)


@pytest.mark.integration
def test_agent_edits_in_sandbox_and_grader_restores_runner(tmp_path: Path) -> None:
    from langbench.execution.sandbox import DockerSandbox
    from langbench.experiments.plan import ExperimentConfig, freeze
    from langbench.experiments.runner import run_attempt

    catalog = Catalog(Path("tasks"))
    variant = catalog.variant("ledger/python/descriptive")
    sandbox = DockerSandbox("langbench-runtime:pilot")
    config = ExperimentConfig.model_validate(
        {
            "name": "test",
            "models": {"probe": {"provider": "responses", "model": "test"}},
            "variants": [variant.id],
            "repetitions": 1,
        }
    )
    plan = freeze(config, catalog, sandbox.image)
    count = 0

    def respond(request: httpx.Request) -> httpx.Response:
        nonlocal count
        count += 1
        if count == 1:
            # Scripted transport verification is not an observation about model performance.
            command = "cat > solution.py <<'END'\n" + catalog.reference(variant) + "END\n"
            command += "printf 'broken runner' > runner.py\n"
            output: list[dict[str, object]] = [
                {
                    "type": "function_call",
                    "name": "shell",
                    "call_id": "one",
                    "arguments": json.dumps({"command": command, "stdin": ""}),
                }
            ]
        else:
            output = [{"type": "message", "content": [{"type": "output_text", "text": "done"}]}]
        return httpx.Response(
            200,
            json={
                "model": "scripted-test",
                "status": "completed",
                "output": output,
                "usage": {
                    "input_tokens": 100,
                    "output_tokens": 30,
                    "input_tokens_details": {"cached_tokens": 0},
                },
            },
        )

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        result = run_attempt(plan, plan.attempts[0], catalog, tmp_path / "attempt", "test", client)
    assert result.grade is not None and result.grade.success
    assert result.status == "completed"
    assert result.total_tokens == 260
    assert result.tool_calls == 1
    assert (tmp_path / "attempt" / "result.json").exists()
    assert (tmp_path / "attempt" / "submission.txt").exists()
    assert result.prompt_digest and result.source_digest


@pytest.mark.integration
def test_provider_failure_is_persisted_and_incomplete_not_dropped(tmp_path: Path) -> None:
    from langbench.execution.sandbox import DockerSandbox
    from langbench.experiments.plan import ExperimentConfig, freeze
    from langbench.experiments.runner import run_attempt

    catalog = Catalog(Path("tasks"))
    config = ExperimentConfig.model_validate(
        {
            "name": "test",
            "models": {"probe": {"provider": "responses", "model": "test"}},
            "variants": ["policy/python/short"],
            "repetitions": 1,
        }
    )
    plan = freeze(config, catalog, DockerSandbox("langbench-runtime:pilot").image)
    with httpx.Client(transport=httpx.MockTransport(lambda _: httpx.Response(429))) as client:
        result = run_attempt(plan, plan.attempts[0], catalog, tmp_path / "attempt", "test", client)
    assert result.status == "provider_error"
    assert result.grade is None
    assert result.total_tokens is None
    assert (tmp_path / "attempt" / "result.json").exists()


def test_failed_request_evidence_is_persisted_without_docker_or_network(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from langbench.experiments import runner
    from langbench.experiments.plan import ExperimentConfig, freeze

    catalog = Catalog(Path("tasks"))
    config = ExperimentConfig.model_validate(
        {
            "name": "failed-request-test",
            "models": {"probe": {"provider": "responses", "model": "test"}},
            "variants": ["policy/python/short"],
            "repetitions": 1,
        }
    )
    plan = freeze(config, catalog, "sha256:mock")
    monkeypatch.setattr(runner, "DockerSandbox", lambda _, **kwargs: None)
    destination = tmp_path / "attempt"
    with httpx.Client(transport=httpx.MockTransport(lambda _: httpx.Response(429))) as client:
        result = runner.run_attempt(
            plan, plan.attempts[0], catalog, destination, "fake-key", client
        )
    assert result.status == "provider_error"
    assert result.total_tokens is None
    trace = json.loads((destination / "provider.json").read_text())
    assert len(trace) == 1
    assert trace[0]["request"]["model"] == "test"
    assert trace[0]["status_code"] == 429
    assert "fake-key" not in (destination / "provider.json").read_text()


@pytest.mark.parametrize(
    ("envelope", "expected_status"),
    [
        (
            {
                "status": "incomplete",
                "incomplete_details": {"reason": "max_output_tokens"},
                "output": [
                    {
                        "type": "function_call",
                        "name": "shell",
                        "call_id": "partial",
                        "arguments": '{"command":"touch should-not-run","stdin":""}',
                    }
                ],
            },
            "truncated",
        ),
        (
            {
                "status": "completed",
                "output": [{"type": "message", "content": [{"type": "refusal", "refusal": "No."}]}],
            },
            "refused",
        ),
        (
            {"status": "failed", "error": {"code": "server_error", "message": "unavailable"}},
            "provider_error",
        ),
    ],
)
def test_terminal_attempts_are_distinguished_and_preserve_available_submission(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    envelope: dict[str, object],
    expected_status: str,
) -> None:
    from langbench.execution.grading import Grade
    from langbench.experiments import runner
    from langbench.experiments.plan import ExperimentConfig, freeze

    catalog = Catalog(Path("tasks"))
    config = ExperimentConfig.model_validate(
        {
            "name": "termination-test",
            "models": {"probe": {"provider": "responses", "model": "test"}},
            "variants": ["policy/python/short"],
            "repetitions": 1,
        }
    )
    plan = freeze(config, catalog, "sha256:mock")
    monkeypatch.setattr(runner, "DockerSandbox", lambda _, **kwargs: None)
    measured_grade = Grade.model_validate(
        {
            "build": {"status": "exited", "exit_code": 0, "stdout": "", "stderr": "", "seconds": 0},
            "execution": None,
            "cases": [],
            "protocol_error": "scripted grading failure",
        }
    )
    monkeypatch.setattr(runner, "grade", lambda *args: measured_grade)
    destination = tmp_path / "attempt"
    with httpx.Client(
        transport=httpx.MockTransport(lambda _: httpx.Response(200, json=envelope))
    ) as client:
        result = runner.run_attempt(
            plan, plan.attempts[0], catalog, destination, "fake-key", client
        )
    assert result.status == expected_status
    assert result.grade == measured_grade
    assert result.tool_calls == 0
    assert (destination / "submission.txt").exists()
    assert len(result.turns) == 1


def test_grading_infrastructure_failure_keeps_complete_provider_accounting(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from decimal import Decimal

    from langbench.experiments import runner
    from langbench.experiments.plan import ExperimentConfig, freeze

    catalog = Catalog(Path("tasks"))
    config = ExperimentConfig.model_validate(
        {
            "name": "grading-outage-test",
            "models": {
                "probe": {
                    "provider": "responses",
                    "model": "test",
                    "pricing": {
                        "input_per_million": "1",
                        "cached_input_per_million": "1",
                        "cache_write_per_million": "1",
                        "output_per_million": "1",
                        "as_of": "2026-10-31",
                    },
                }
            },
            "variants": ["policy/python/short"],
            "repetitions": 1,
        }
    )
    plan = freeze(config, catalog, "sha256:mock")
    monkeypatch.setattr(runner, "DockerSandbox", lambda _, **kwargs: None)

    def unavailable_grader(*args: object) -> None:
        raise RuntimeError("scripted Docker outage")

    monkeypatch.setattr(runner, "grade", unavailable_grader)
    envelope = {
        "status": "completed",
        "output": [],
        "usage": {
            "input_tokens": 100,
            "output_tokens": 30,
            "input_tokens_details": {"cached_tokens": 0},
        },
    }
    with httpx.Client(
        transport=httpx.MockTransport(lambda _: httpx.Response(200, json=envelope))
    ) as client:
        result = runner.run_attempt(
            plan, plan.attempts[0], catalog, tmp_path / "attempt", "fake-key", client
        )
    assert result.status == "infrastructure_error"
    assert result.grade is None
    assert result.total_tokens == 130
    assert result.cost_usd == Decimal("0.00013")


def test_failed_later_request_preserves_known_usage_and_exact_price_lower_bounds(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from decimal import Decimal

    from langbench.experiments import runner
    from langbench.experiments.plan import ExperimentConfig, freeze

    catalog = Catalog(Path("tasks"))
    config = ExperimentConfig.model_validate(
        {
            "name": "partial-accounting-test",
            "models": {
                "probe": {
                    "provider": "responses",
                    "model": "fake-model",
                    "pricing": {
                        "input_per_million": "1",
                        "cached_input_per_million": "0.1",
                        "cache_write_per_million": "1.25",
                        "output_per_million": "5",
                        "as_of": "2026-10-31",
                    },
                }
            },
            "variants": ["policy/python/short"],
            "repetitions": 1,
        }
    )
    plan = freeze(config, catalog, "sha256:mock")
    monkeypatch.setattr(runner, "DockerSandbox", lambda _, **kwargs: None)
    requests = 0

    def respond(request: httpx.Request) -> httpx.Response:
        nonlocal requests
        requests += 1
        if requests == 2:
            return httpx.Response(429)
        return httpx.Response(
            200,
            json={
                "status": "completed",
                "output": [
                    {
                        "type": "function_call",
                        "call_id": "malformed-does-not-execute",
                        "name": "shell",
                        "arguments": "{}",
                    }
                ],
                "usage": {
                    "input_tokens": 100,
                    "output_tokens": 30,
                    "input_tokens_details": {"cached_tokens": 40, "cache_write_tokens": 20},
                },
            },
        )

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        result = runner.run_attempt(
            plan, plan.attempts[0], catalog, tmp_path / "attempt", "fake-key", client
        )
    assert requests == 2
    assert result.status == "provider_error"
    assert result.total_tokens is None and result.cost_usd is None
    assert result.known_tokens == 130
    # 40 uncached + 40 cached*0.1 + 20 writes*1.25 + 30 output*5.
    assert result.known_cost_usd == Decimal("0.000219")
    persisted = runner.AttemptResult.model_validate_json(
        (tmp_path / "attempt" / "result.json").read_text()
    )
    assert persisted.known_tokens == 130
    assert persisted.known_cost_usd == Decimal("0.000219")
