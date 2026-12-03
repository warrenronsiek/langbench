# @feature execution
# @spec docs/features/execution.md
# @entrypoint grade
from pathlib import Path
from tempfile import TemporaryDirectory

from langbench.catalog.models import Case, Record, Variant
from langbench.catalog.store import Catalog
from langbench.execution.sandbox import CommandResult, DockerSandbox


class CaseResult(Record):
    id: str
    kind: str
    requirement: str
    expected: str
    actual: str | None
    passed: bool


class Grade(Record):
    build: CommandResult
    execution: CommandResult | None
    cases: tuple[CaseResult, ...]
    protocol_error: str | None

    @property
    def success(self) -> bool:
        return (
            self.build.exit_code == 0
            and self.execution is not None
            and self.execution.exit_code == 0
            and self.protocol_error is None
            and bool(self.cases)
            and all(case.passed for case in self.cases)
        )


class FixtureValidation(Record):
    variant: str
    reference: Grade
    starter: Grade

    @property
    def valid(self) -> bool:
        return (
            self.reference.success
            and not self.starter.success
            and self.starter.build.exit_code == 0
            and self.starter.execution is not None
            and self.starter.execution.exit_code == 0
            and all(case.passed for case in self.starter.cases if case.kind == "regression")
            and any(not case.passed for case in self.starter.cases if case.kind == "feature")
        )


def read_submission(path: Path) -> str:
    if path.is_symlink() or not path.is_file():
        raise ValueError("submission must be a regular source file")
    if path.stat().st_size > 262144:
        raise ValueError("submission source too large (maximum 256 KiB)")
    return path.read_text()


def grade(
    catalog: Catalog,
    variant: Variant,
    source: str,
    sandbox: DockerSandbox,
    execution_seconds: float = 10,
) -> Grade:
    """Reconstruct a pristine runner; never trust solver tests, runners, or executables."""
    return grade_cases(
        catalog, variant, source, sandbox, catalog.task(variant.task).cases, execution_seconds
    )


def grade_cases(
    catalog: Catalog,
    variant: Variant,
    source: str,
    sandbox: DockerSandbox,
    cases: tuple[Case, ...],
    execution_seconds: float = 10,
) -> Grade:
    """Run an explicit case population through a pristine transport inside Docker."""
    with TemporaryDirectory(prefix="langbench-grade-") as temporary:
        workspace = Path(temporary) / "work"
        catalog.materialize(variant, workspace)
        (workspace / variant.source).write_text(source)
        build = sandbox.run(workspace, variant.build or "true", timeout=40)
        execution = None
        lines: list[str] = []
        protocol_error = None
        if build.exit_code == 0:
            execution = sandbox.run(
                workspace,
                variant.run,
                stdin="\n".join(case.stdin for case in cases) + "\n",
                timeout=execution_seconds,
            )
            lines = execution.stdout.splitlines()
            if len(lines) != len(cases):
                protocol_error = f"expected {len(cases)} output lines, received {len(lines)}"
        results = tuple(
            CaseResult(
                id=case.id,
                kind=case.kind,
                requirement=case.requirement,
                expected=case.stdout,
                actual=lines[index].strip() if index < len(lines) else None,
                passed=index < len(lines) and lines[index].strip() == case.stdout,
            )
            for index, case in enumerate(cases)
        )
        return Grade(build=build, execution=execution, cases=results, protocol_error=protocol_error)
