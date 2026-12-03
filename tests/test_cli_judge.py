# @feature architecture-tooling
# @spec docs/features/architecture-tooling.md
"""Judge destinations must be reserved before any billable assessment."""

import json
from pathlib import Path

import httpx
import pytest

from langbench import cli
from langbench.catalog.store import Catalog
from langbench.execution.grading import CaseResult, Grade
from langbench.execution.sandbox import CommandResult
from langbench.experiments.judge import Assessment, JudgeResult
from langbench.experiments.plan import ExperimentConfig, freeze
from langbench.experiments.runner import AttemptResult
from langbench.providers.api import ModelConfig


def judge_arguments(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, output: Path) -> list[str]:
    catalog = Catalog(Path("tasks"))
    config = ExperimentConfig.model_validate(
        {
            "name": "judge-destination-test",
            "models": {"probe": {"provider": "responses", "model": "mock-implementer"}},
            "variants": ["ledger/python/descriptive"],
            "repetitions": 1,
        }
    )
    plan = freeze(config, catalog, "sha256:mock")
    path = tmp_path / "plan.json"
    path.write_text(plan.model_dump_json())
    attempt = tmp_path / "attempt"
    attempt.mkdir()
    command = CommandResult(status="exited", exit_code=0, stdout="0\n", stderr="", seconds=0)
    grade = Grade(
        build=command,
        execution=command,
        cases=(
            CaseResult(
                id="example",
                kind="regression",
                requirement="balance",
                expected="0",
                actual="0",
                passed=True,
            ),
        ),
        protocol_error=None,
    )
    result = AttemptResult(
        attempt=plan.attempts[0],
        started_at="2026-10-31T12:00:00Z",
        image=plan.image,
        catalog_digest=plan.catalog_digest,
        harness_digest=plan.harness_digest,
        prompt_digest="mock",
        source_digest=None,
        status="completed",
        error=None,
        turns=(),
        tool_calls=0,
        implementation_seconds=0,
        grade=grade,
        total_tokens=None,
        cost_usd=None,
    )
    (attempt / "result.json").write_text(result.model_dump_json())
    (attempt / "submission.txt").write_text("def solve(line): return 0\n")
    judge = tmp_path / "judge.toml"
    judge.write_text(
        '[judge]\nprovider="responses"\nmodel="mock-judge"\napi_key_env="JUDGE_TEST_API_KEY"\n'
    )
    monkeypatch.setenv("JUDGE_TEST_API_KEY", "fake-unit-test-key")
    return ["judge", str(path), str(attempt), str(judge), "--output", str(output)]


def completed_assessment(config: ModelConfig) -> JudgeResult:
    return JudgeResult(
        config=config,
        status="assessed",
        assessment=Assessment(
            summary="Mock assessment",
            requirements=(),
            limitations=(),
            contradicts_executable_grade=False,
        ),
        turn=None,
        cost_usd=None,
        error=None,
    )


@pytest.mark.parametrize("failure", ["parent_is_file", "write_denied"])
def test_invalid_judge_destination_fails_before_paid_assessment(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, failure: str
) -> None:
    output = tmp_path / "destination" / "judge.json"
    arguments = judge_arguments(tmp_path, monkeypatch, output)
    if failure == "parent_is_file":
        output.parent.write_text("This parent is a file.")
    else:
        original = cli._save_new

        def denied(path: Path, text: str) -> None:
            if path == output:
                raise PermissionError("assessment destination is not writable")
            original(path, text)

        monkeypatch.setattr(cli, "_save_new", denied)
    calls = 0

    def assess(
        config: ModelConfig,
        api_key: str,
        client: httpx.Client,
        contract: str,
        reference: str,
        submission: str,
        evidence: str,
    ) -> JudgeResult:
        nonlocal calls
        calls += 1
        return completed_assessment(config)

    monkeypatch.setattr(cli, "assess", assess)
    assert cli.main(arguments) == 1
    assert calls == 0


@pytest.mark.parametrize("interrupted", [False, True])
def test_failed_judge_keeps_reservation_and_blocks_automatic_retry(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, interrupted: bool
) -> None:
    output = tmp_path / "assessments" / "judge.json"
    arguments = judge_arguments(tmp_path, monkeypatch, output)
    calls = 0

    def assess(
        config: ModelConfig,
        api_key: str,
        client: httpx.Client,
        contract: str,
        reference: str,
        submission: str,
        evidence: str,
    ) -> JudgeResult:
        nonlocal calls
        calls += 1
        if interrupted:
            raise KeyboardInterrupt()
        raise RuntimeError("assessment interrupted after possible provider expenditure")

    monkeypatch.setattr(cli, "assess", assess)
    if interrupted:
        assert cli.main(arguments) == 130
    else:
        assert cli.main(arguments) == 1
    sentinel = json.loads(output.read_text())
    assert sentinel["status"] == "assessment_in_progress"
    assert "inspect" in sentinel["message"].lower()
    assert cli.main(arguments) == 1
    assert calls == 1
    assert json.loads(output.read_text()) == sentinel


def test_completed_judge_replaces_its_reservation_with_valid_result_and_never_overwrites(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    output = tmp_path / "assessments" / "judge.json"
    arguments = judge_arguments(tmp_path, monkeypatch, output)
    calls = 0

    def assess(
        config: ModelConfig,
        api_key: str,
        client: httpx.Client,
        contract: str,
        reference: str,
        submission: str,
        evidence: str,
    ) -> JudgeResult:
        nonlocal calls
        calls += 1
        assert json.loads(output.read_text())["status"] == "assessment_in_progress"
        return completed_assessment(config)

    monkeypatch.setattr(cli, "assess", assess)
    assert cli.main(arguments) == 0
    saved = output.read_text()
    assert JudgeResult.model_validate_json(saved).status == "assessed"
    assert cli.main(arguments) == 1
    assert calls == 1
    assert output.read_text() == saved
