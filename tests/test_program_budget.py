# @feature execution
# @spec docs/features/execution.md
"""A prospective program deadline is frozen and reaches every grading population."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from langbench.catalog.models import Case, Language, Naming, Task, Variant
from langbench.catalog.store import Catalog
from langbench.execution.grading import Grade, grade
from langbench.execution.sandbox import CommandResult, DockerSandbox
from langbench.execution.submission import public_feedback
from langbench.experiments.plan import Budget, ExperimentConfig, freeze


def program_catalog(tmp_path: Path) -> tuple[Catalog, Variant]:
    case = Case(id="one", kind="feature", requirement="one", stdin="1", stdout="OK")
    task = Task(id="deadline", title="Deadline test", cases=(case,), examples=(case,))
    variant = Variant(
        task=task.id,
        language=Language.PYTHON,
        naming=Naming.DESCRIPTIVE,
        source="solution.py",
        build="build",
        run="execute",
    )
    directory = tmp_path / "catalog/deadline/variants/python/descriptive"
    (directory / "starter").mkdir(parents=True)
    (directory / "reference").mkdir()
    (directory / "starter/solution.py").write_text("starter")
    (directory / "reference/solution.py").write_text("reference")
    (directory / "variant.json").write_text(variant.model_dump_json())
    (tmp_path / "catalog/deadline/task.json").write_text(task.model_dump_json())
    (tmp_path / "catalog/deadline/contract.md").write_text("Test fixture")
    return Catalog(tmp_path / "catalog"), variant


class DeadlineSandbox(DockerSandbox):
    def __init__(self) -> None:
        self.image = "sha256:mock"
        self.output_limit = 131072
        self.deadlines: list[tuple[str, float]] = []

    def run(
        self, workspace: Path, command: str, stdin: str = "", timeout: float = 20
    ) -> CommandResult:
        self.deadlines.append((command, timeout))
        return CommandResult(
            status="exited",
            exit_code=0,
            stdout="OK\n" if command == "execute" else "",
            stderr="",
            seconds=0,
        )


def test_program_budget_keeps_old_default_and_is_part_of_the_frozen_plan(tmp_path: Path) -> None:
    assert Budget().program_seconds == 10
    assert Budget(program_seconds=30).program_seconds == 30
    assert Budget(program_seconds=60).program_seconds == 60
    for invalid in (0, -1, 60.01):
        with pytest.raises(ValidationError):
            Budget(program_seconds=invalid)
    catalog, variant = program_catalog(tmp_path)
    config = ExperimentConfig.model_validate(
        {
            "name": "deadline",
            "models": {"probe": {"provider": "responses", "model": "mock"}},
            "variants": [variant.id],
            "repetitions": 1,
            "budget": {"program_seconds": 30},
        }
    )
    extended = freeze(config, catalog, "sha256:mock")
    assert extended.config.budget.program_seconds == 30
    assert extended != freeze(
        config.model_copy(update={"budget": Budget()}), catalog, "sha256:mock"
    )


@pytest.mark.parametrize("population", ["hidden", "public"])
@pytest.mark.parametrize("seconds", [None, 30])
def test_public_and_hidden_grading_pin_only_program_execution_deadline(
    tmp_path: Path, population: str, seconds: float | None
) -> None:
    catalog, variant = program_catalog(tmp_path)
    sandbox = DeadlineSandbox()
    operation = grade if population == "hidden" else public_feedback
    if seconds is None:
        observed = operation(catalog, variant, "source", sandbox)
    else:
        observed = operation(catalog, variant, "source", sandbox, execution_seconds=seconds)
    assert observed.success
    assert sandbox.deadlines == [("build", 40), ("execute", 10 if seconds is None else seconds)]


def test_verify_records_and_passes_the_explicit_program_deadline(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import json

    from langbench import cli

    catalog, _ = program_catalog(tmp_path)
    sandbox = DeadlineSandbox()
    seconds_seen: list[float] = []

    def measured_grade(
        actual: Catalog,
        variant: Variant,
        source: str,
        runtime: DockerSandbox,
        execution_seconds: float = 10,
    ) -> Grade:
        assert actual.root == catalog.root and runtime is sandbox
        seconds_seen.append(execution_seconds)
        result = grade(actual, variant, source, runtime, execution_seconds)
        if source == "starter":
            result = result.model_copy(
                update={
                    "cases": tuple(
                        case.model_copy(update={"actual": "wrong", "passed": False})
                        for case in result.cases
                    )
                }
            )
        return result

    monkeypatch.setattr(cli, "DockerSandbox", lambda *args, **kwargs: sandbox)
    monkeypatch.setattr(cli, "grade", measured_grade)
    destination = tmp_path / "verification.json"
    assert (
        cli.main(
            [
                "--tasks",
                str(catalog.root),
                "verify",
                "--program-seconds",
                "30",
                "--output",
                str(destination),
            ]
        )
        == 0
    )
    assert seconds_seen == [30, 30]
    assert json.loads(destination.read_text())["program_seconds"] == 30
