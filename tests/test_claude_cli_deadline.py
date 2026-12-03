# @feature providers
# @feature experiments
# @spec docs/features/providers.md
# @spec docs/features/experiments.md
"""A scripted Claude deadline still allows private grading of the edited source."""

import json
import subprocess
from collections.abc import Sequence
from pathlib import Path
from typing import Literal

import httpx
import pytest

from langbench.catalog.store import Catalog
from langbench.execution.grading import Grade
from langbench.execution.sandbox import CommandResult
from langbench.experiments import runner
from langbench.experiments.plan import ExperimentConfig, freeze
from langbench.providers import claude_cli
from langbench.providers.api import CodexRuntime
from langbench.providers.recovery import ProviderDeadline


@pytest.mark.parametrize("completion", ["model-stop", "compile-gated"])
@pytest.mark.parametrize("quota_seconds", [0.0, 15.0])
def test_claude_deadline_grades_last_edited_source(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    completion: Literal["model-stop", "compile-gated"],
    quota_seconds: float,
) -> None:
    model = "claude-haiku-5-5"
    source = "# an accepted edit before the deadline\n"
    runtime = CodexRuntime(version="2.1.319", sha256="a" * 64)
    catalog = Catalog(Path("tasks"))
    config = ExperimentConfig.model_validate(
        {
            "name": "claude-deadline",
            "interaction": "workspace-edit",
            "completion": completion,
            "models": {
                "haiku": {
                    "provider": "claude-cli",
                    "model": model,
                    "reasoning_effort": "medium",
                    "claude_cli": runtime,
                }
            },
            "repetitions": 1,
            "variants": ["ledger/python/descriptive"],
        }
    )
    plan = freeze(config, catalog, "sha256:mocked")
    destination = tmp_path / "attempt"
    requests: list[bytes] = []
    graded: list[str] = []
    events = [
        {
            "type": "system",
            "subtype": "init",
            "model": model,
            "apiKeySource": "none",
            "tools": ["StructuredOutput"],
            "skills": [],
            "mcp_servers": [],
            "plugins": [],
        },
        {"type": "assistant", "message": {"model": model, "stop_reason": "tool_use"}},
        {
            "type": "result",
            "subtype": "success",
            "is_error": False,
            "num_turns": 2,
            "structured_output": {
                "actions": [{"operation": "write_solution", "arguments": {"source": source}}],
                "text": "",
            },
            "modelUsage": {model: {}},
            "usage": {
                "input_tokens": 9,
                "output_tokens": 3,
                "cache_read_input_tokens": 4,
                "cache_creation_input_tokens": 2,
            },
        },
    ]

    def invoke(
        command: Sequence[str | Path],
        *,
        input: bytes | None = None,
        timeout: float,
        **kwargs: object,
    ) -> subprocess.CompletedProcess[bytes]:
        if "auth" in command:
            auth = b'{"loggedIn":true,"authMethod":"claude.ai","apiProvider":"firstParty"}'
            return subprocess.CompletedProcess(command, 0, stdout=auth, stderr=b"")
        assert input is not None and 0 < timeout <= config.budget.max_seconds
        requests.append(input)
        if len(requests) == 2:
            if quota_seconds:
                raise ProviderDeadline("expired after quota wait", quota_seconds)
            raise subprocess.TimeoutExpired(command, timeout)
        output = "\n".join(json.dumps(event) for event in events).encode()
        return subprocess.CompletedProcess(command, 0, stdout=output, stderr=b"")

    def grade_source(*args: object) -> Grade:
        assert len(requests) == 2
        assert args[2] == source
        graded.append(source)
        build = CommandResult(status="exited", exit_code=0, stdout="", stderr="", seconds=0)
        return Grade(build=build, execution=None, cases=(), protocol_error="EVALUATOR_ONLY")

    monkeypatch.setattr(claude_cli, "inspect_claude_cli", lambda: (Path("/mock/claude"), runtime))
    monkeypatch.setattr(subprocess, "run", invoke)
    monkeypatch.setattr(runner, "DockerSandbox", lambda *args, **kwargs: object())
    monkeypatch.setattr(runner, "compile_submission", lambda *args: pytest.fail("completion check"))
    monkeypatch.setattr(runner, "grade", grade_source)
    with httpx.Client(
        transport=httpx.MockTransport(lambda req: pytest.fail("API request"))
    ) as client:
        result = runner.run_attempt(plan, plan.attempts[0], catalog, destination, "", client)

    assert result.infrastructure_seconds == quota_seconds
    assert result.status == "budget_exhausted" and result.error is None
    assert graded == [source] and result.grade is not None
    assert (destination / "submission.txt").read_bytes() == source.encode()
    assert result.compilation_checks == ()
    assert result.known_tokens == 18 and result.total_tokens is None
    assert len(result.turns) == 1
    trace = json.loads((destination / "provider.json").read_text())
    if quota_seconds == 0:
        assert trace[-1]["failure"] == "deadline exceeded"
    assert all(b"EVALUATOR_ONLY" not in packet for packet in requests)
