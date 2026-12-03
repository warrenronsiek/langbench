# @feature reporting
# @spec docs/features/reporting.md
# @boundary Synthetic saved observations through mocked execution/provider boundaries only.
import json
from pathlib import Path

import httpx
import pytest

from langbench.catalog.models import Case, Task, Variant
from langbench.catalog.store import Catalog
from langbench.execution.grading import CaseResult, Grade
from langbench.execution.sandbox import CommandResult
from langbench.experiments import runner
from langbench.experiments.plan import ExperimentConfig, Plan, freeze
from langbench.providers.api import ModelConfig, ToolResult, Turn
from scripts.control_analysis import analyze

OBS = "OK I 7 F 50 T 1 I 2 H 1 0 I 9 K 1 W 1 A 0"
IR = "IR 2 1 80 0 1 -1 -1 0 0 2 1 7 30 0"


def saved_population(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Plan, Catalog, Path]:
    root = tmp_path / "catalog"
    family = root / "reentrant-control"
    family.mkdir(parents=True)
    outputs = {
        "0": "OK U F 0 T 0 H 0",
        "1": IR + " RUN OK U F 0 T 0 H 0",
        "2": OBS,
        "3": IR + " RUN " + OBS,
        "4": IR + " RUN " + OBS,
        "5": IR + " RUN1 " + OBS + " RUN2 " + OBS,
    }
    cases = tuple(
        Case(
            id="m" + mode,
            kind="regression" if mode in {"0", "1"} else "feature",
            requirement="synthetic mode" + mode,
            stdin=mode + " synthetic",
            stdout=output,
        )
        for mode, output in outputs.items()
    )
    public = Case(id="public", kind="feature", requirement="visible", stdin="2 public", stdout=OBS)
    task = Task(
        id="reentrant-control", title="synthetic evidence only", cases=cases, examples=(public,)
    )
    (family / "task.json").write_text(task.model_dump_json())
    (family / "contract.md").write_text("Synthetic complete evidence; never execute this source.")
    for language, extension in {
        "python": "py",
        "javascript": "mjs",
        "rust": "rs",
        "c": "h",
    }.items():
        variant = Variant.model_validate(
            dict(
                task=task.id,
                language=language,
                naming="descriptive",
                source="solution." + extension,
                build="",
                run="fake",
            )
        )
        directory = family / "variants" / language / "descriptive"
        (directory / "starter").mkdir(parents=True)
        (directory / "variant.json").write_text(variant.model_dump_json())
        (directory / "starter" / variant.source).write_text("seed\n")
    catalog = Catalog(root)
    config = ExperimentConfig.model_validate(
        dict(
            name="synthetic-control",
            interaction="source-edits",
            repetitions=6,
            parallelism=4,
            models={
                label: dict(
                    provider="codex",
                    model=model,
                    reasoning_effort="medium",
                    codex=dict(
                        version="codex-cli 0.162.1",
                        sha256="74c6a6d263f40d65f99c27a815275f5b4ed0bcc2baecc396b4cf3255498bdfc0",
                    ),
                )
                for label, model in (("terra", "gpt-6.1-terra"), ("luna", "gpt-6-luna"))
            },
            budget=dict(
                max_turns=3,
                max_output_tokens="provider-default",
                max_reported_tokens=720000,
                max_seconds=1200,
                runtime_output_bytes=1048576,
                program_seconds=30,
            ),
        )
    )
    plan = freeze(config, catalog, "sha256:synthetic")
    command = CommandResult(status="exited", exit_code=0, stdout="", stderr="", seconds=0)
    current = {"fail": False}

    class Session:
        trace: list[object]

        def __init__(self, config: ModelConfig) -> None:
            self.model = config.model
            self.index = 0
            self.trace = []

        def turn(
            self,
            prompt: str,
            results: tuple[ToolResult, ...],
            max_output: int | None,
            timeout: float,
        ) -> Turn:
            self.index += 1
            return Turn(
                text=json.dumps(
                    {"edits": [{"old": "seed", "new": "delivered"}] if self.index == 1 else []}
                ),
                calls=(),
                usage=None,
                cumulative_tokens=self.index * 10,
                model=self.model,
                stop="complete",
                termination="complete",
            )

        def close(self) -> None:
            pass

    def grade_for(selected: tuple[Case, ...], fail: bool = False) -> Grade:
        results = []
        for case in selected:
            answer = (
                case.stdout.replace("OK I 7", "OK I 8") if fail and case.id == "m3" else case.stdout
            )
            results.append(
                CaseResult(
                    id=case.id,
                    kind=case.kind,
                    requirement=case.requirement,
                    expected=case.stdout,
                    actual=answer,
                    passed=answer == case.stdout,
                )
            )
        return Grade(build=command, execution=command, cases=tuple(results), protocol_error=None)

    monkeypatch.setattr(runner, "create_session", lambda config, *args: Session(config))
    monkeypatch.setattr(runner, "DockerSandbox", lambda *args, **kwargs: object())
    monkeypatch.setattr(runner, "public_feedback", lambda *args, **kwargs: grade_for((public,)))
    monkeypatch.setattr(runner, "grade", lambda *args, **kwargs: grade_for(cases, current["fail"]))
    directory = tmp_path / "attempts"
    with httpx.Client(transport=httpx.MockTransport(lambda _: httpx.Response(500))) as client:
        for attempt in plan.attempts:
            current["fail"] = attempt.repetition >= 2 or (
                attempt.model == "luna" and "/c/" in attempt.variant
            )
            runner.run_attempt(plan, attempt, catalog, directory / attempt.id, "", client)
    return plan, catalog, directory


def test_full_population_replays144_edits_and_preserves_diagnostic_floor(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    plan, catalog, directory = saved_population(tmp_path, monkeypatch)
    report = analyze(plan, directory, catalog)
    assert report["decision"] == "admit" and not report["artifact_issues"]
    assert report["population"]["scheduled"] == report["population"]["graded"] == 48
    assert report["population"]["applied_revisions"] == 144
    assert (
        report["population"]["exact_successes"]
        == report["population"]["behavioral_successes"]
        == 14
    )
    assert report["population"]["known_tokens_lower_bound"] == 1440
    assert report["luna_diagnostic_floors"] == ["luna/c"]


@pytest.mark.parametrize("damage", ["missing", "source", "foreign", "served-model"])
def test_full_population_rejects_missing_or_corrupt_saved_evidence(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, damage: str
) -> None:
    plan, catalog, directory = saved_population(tmp_path, monkeypatch)
    saved = directory / plan.attempts[0].id
    if damage == "missing":
        (saved / "result.json").unlink()
    elif damage == "source":
        (saved / "revisions/2/source.txt").write_text("tampered")
    elif damage == "foreign":
        (directory / "foreign").mkdir()
        (directory / "foreign/result.json").write_text((saved / "result.json").read_text())
    else:
        payload = json.loads((saved / "result.json").read_text())
        payload["turns"][0]["model"] = "stronger-mislabeled-model"
        (saved / "result.json").write_text(json.dumps(payload))
    report = analyze(plan, directory, catalog)
    assert report["decision"] == "do-not-admit" and report["artifact_issues"]
    assert report["population"]["scheduled"] == 48
