# @feature experiments
# @feature execution
# @spec docs/features/experiments.md
# @spec docs/features/execution.md
# @boundary Scripted provider and compiler results exercise orchestration without native execution.
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
from typing import cast

import httpx
import pytest

from langbench.catalog.store import Catalog
from langbench.execution import grading
from langbench.execution.grading import CaseResult, Grade
from langbench.execution.sandbox import CommandResult, DockerSandbox
from langbench.experiments import runner
from langbench.experiments.plan import ExperimentConfig, Plan, freeze
from langbench.providers.api import ProviderBlocked, ToolCall, ToolResult, Turn


def exited(code: int = 0, stderr: str = "") -> CommandResult:
    return CommandResult(status="exited", exit_code=code, stdout="", stderr=stderr, seconds=0)


def completion_plan(catalog: Catalog, turns: int = 6) -> Plan:
    config = ExperimentConfig.model_validate(
        {
            "name": "compiler-completion-gate",
            "models": {"probe": {"provider": "responses", "model": "scripted"}},
            "variants": ["ledger/python/descriptive"],
            "repetitions": 1,
            "budget": {"max_turns": turns},
        }
    ).model_copy(update={"completion": "compile-gated"})
    return freeze(config, catalog, "sha256:mock")


def message(command: str | None = None) -> Turn:
    return Turn(
        text="done" if command is None else "editing",
        calls=() if command is None else (ToolCall(id=command, name="shell", command=command),),
        usage=None,
        model="scripted",
        stop="completed",
        termination="complete" if command is None else "tool_use",
    )


class ScriptedSession:
    def __init__(self, turns: list[Turn]) -> None:
        self.script = iter(turns)
        self.prompts: list[str] = []
        self.trace: list[dict[str, str]] = []

    def turn(
        self, prompt: str, results: tuple[ToolResult, ...], cap: int | None, timeout: float
    ) -> Turn:
        self.prompts.append(prompt)
        self.trace.append({"request": prompt})
        return next(self.script)

    def close(self) -> None:
        pass


class ScriptedSandbox:
    def __init__(self, runner_bytes: bytes) -> None:
        self.runner_bytes = runner_bytes
        self.build_sources: list[str] = []
        self.solver_workspace: Path | None = None

    def run(
        self, workspace: Path, command: str, stdin: str = "", timeout: float = 20
    ) -> CommandResult:
        source = workspace / "solution.py"
        if command.startswith("write-"):
            self.solver_workspace = workspace
            source.write_text(command.removeprefix("write-"))
            (workspace / "runner.py").write_text("tampered runner")
            return exited()
        assert command == "python3 -m py_compile solution.py"
        self.build_sources.append(source.read_text())
        # Harness compilation must reconstruct the public runner, rather than trust this edit.
        if workspace != self.solver_workspace:
            assert (workspace / "runner.py").read_bytes() == self.runner_bytes
        return exited() if source.read_text() == "fixed" else exited(1, "compiler: broken source")


def hidden_grade(source: str) -> Grade:
    return Grade(
        build=exited(),
        execution=exited(),
        protocol_error=None,
        cases=(
            CaseResult(
                id="hidden",
                kind="feature",
                requirement="EVALUATOR_ONLY_SECRET",
                expected="EVALUATOR_ONLY_SECRET",
                actual=source,
                passed=source == "fixed",
            ),
        ),
    )


def test_compiler_failure_continues_model_with_build_only_feedback_before_one_hidden_grade(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    catalog = Catalog(Path("tasks"))
    variant = catalog.variant("ledger/python/descriptive")
    sandbox = ScriptedSandbox((catalog.directory(variant) / "starter/runner.py").read_bytes())
    session = ScriptedSession(
        [message("write-broken"), message(), message("write-fixed"), message()]
    )
    monkeypatch.setattr(runner, "create_session", lambda *args: session)
    monkeypatch.setattr(runner, "DockerSandbox", lambda *args, **kwargs: sandbox)
    graded: list[str] = []

    def grade(*args: object) -> Grade:
        assert isinstance(args[2], str)
        graded.append(args[2])
        return hidden_grade(args[2])

    monkeypatch.setattr(runner, "grade", grade)
    plan = completion_plan(catalog)
    destination = tmp_path / "attempt"
    with httpx.Client() as client:
        result = runner.run_attempt(plan, plan.attempts[0], catalog, destination, "", client)
    assert len(session.prompts) == 4
    feedback = json.loads(session.prompts[2])
    assert feedback["compilation_feedback"]["build"]["stderr"] == "compiler: broken source"
    assert "EVALUATOR_ONLY_SECRET" not in session.prompts[2]
    assert "cases" not in feedback["compilation_feedback"]
    assert result.status == "completed"
    assert graded == ["fixed"]
    assert sandbox.build_sources == ["broken", "fixed"]
    checks = json.loads((destination / "compilation-checks.json").read_text())
    assert [check["source_sha256"] for check in checks] == [
        hashlib.sha256(source.encode()).hexdigest() for source in ["broken", "fixed"]
    ]
    for index, source in enumerate(["broken", "fixed"], 1):
        snapshot = destination / "compilation" / str(index)
        assert (snapshot / "source.txt").read_text() == source
        assert json.loads((snapshot / "build.json").read_text()) == checks[index - 1]["build"]


def test_last_edit_is_compiled_even_after_prior_successful_model_compilation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    catalog = Catalog(Path("tasks"))
    variant = catalog.variant("ledger/python/descriptive")
    sandbox = ScriptedSandbox((catalog.directory(variant) / "starter/runner.py").read_bytes())
    session = ScriptedSession(
        [
            message("write-fixed"),
            message("python3 -m py_compile solution.py"),
            message("write-broken"),
            message(),
        ]
    )
    monkeypatch.setattr(runner, "create_session", lambda *args: session)
    monkeypatch.setattr(runner, "DockerSandbox", lambda *args, **kwargs: sandbox)
    monkeypatch.setattr(runner, "grade", lambda *args: hidden_grade("broken"))
    plan = completion_plan(catalog, turns=4)
    with httpx.Client() as client:
        result = runner.run_attempt(
            plan, plan.attempts[0], catalog, tmp_path / "attempt", "", client
        )
    assert result.status == "budget_exhausted"
    assert sandbox.build_sources == ["fixed", "broken"]
    assert result.grade is not None and not result.grade.success


@pytest.mark.parametrize(
    ("identifier", "expected"),
    [
        ("ledger/python/descriptive", "python3 -m py_compile solution.py"),
        ("ledger/javascript/descriptive", "node --check solution.mjs"),
        ("ledger/c/descriptive", "gcc -std=c11 -O0 runner.c -o program"),
        ("ledger/rust/descriptive", "rustc --edition=2021 runner.rs -o program"),
    ],
)
def test_compile_submission_runs_only_native_build_with_pristine_public_files(
    identifier: str, expected: str
) -> None:
    catalog = Catalog(Path("tasks"))
    variant = catalog.variant(identifier)
    calls: list[str] = []

    class BuildOnlySandbox:
        def run(
            self, workspace: Path, command: str, stdin: str = "", timeout: float = 20
        ) -> CommandResult:
            assert (workspace / variant.source).read_text() == "submitted source"
            assert not (workspace / "task.json").exists()
            assert stdin == "" and timeout == 17
            calls.append(command)
            return exited()

    build = grading.compile_submission(
        catalog, variant, "submitted source", cast(DockerSandbox, BuildOnlySandbox()), 17
    )
    assert build == exited() and calls == [expected]


def test_infrastructure_wait_is_excluded_from_active_implementation_budget(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    catalog = Catalog(Path("tasks"))
    variant = catalog.variant("ledger/python/descriptive")
    sandbox = ScriptedSandbox((catalog.directory(variant) / "starter/runner.py").read_bytes())
    elapsed = 0.0
    timeouts: list[float] = []

    class RecoverySession(ScriptedSession):
        def turn(
            self, prompt: str, results: tuple[ToolResult, ...], cap: int | None, timeout: float
        ) -> Turn:
            nonlocal elapsed
            timeouts.append(timeout)
            if len(timeouts) == 1:
                elapsed += 900
                return message("write-fixed").model_copy(update={"infrastructure_seconds": 890.0})
            elapsed += 1
            return message()

    session = RecoverySession([])
    monkeypatch.setattr(runner, "create_session", lambda *args: session)
    monkeypatch.setattr(runner, "DockerSandbox", lambda *args, **kwargs: sandbox)
    monkeypatch.setattr(runner, "grade", lambda *args: hidden_grade("fixed"))
    monkeypatch.setattr(runner, "time", SimpleNamespace(monotonic=lambda: elapsed))
    initial = completion_plan(catalog)
    plan = freeze(
        initial.config.model_copy(
            update={"budget": initial.config.budget.model_copy(update={"max_seconds": 15})}
        ),
        catalog,
        initial.image,
    )
    with httpx.Client() as client:
        result = runner.run_attempt(
            plan, plan.attempts[0], catalog, tmp_path / "attempt", "", client
        )
    assert result.implementation_seconds == 11
    assert timeouts == [15, 5]


def test_blocked_provider_preserves_public_source_without_scoring_or_following_symlinks(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    catalog = Catalog(Path("tasks"))
    variant = catalog.variant("ledger/python/descriptive")
    sandbox = ScriptedSandbox((catalog.directory(variant) / "starter/runner.py").read_bytes())
    secret = tmp_path / "outside-workspace"
    secret.write_text("DO_NOT_COPY")

    class BlockedSession(ScriptedSession):
        def turn(
            self, prompt: str, results: tuple[ToolResult, ...], cap: int | None, timeout: float
        ) -> Turn:
            if not self.trace:
                return super().turn(prompt, results, cap, timeout)
            assert sandbox.solver_workspace is not None
            public_runner = sandbox.solver_workspace / "runner.py"
            public_runner.unlink()
            public_runner.symlink_to(secret)
            self.trace.append({"request": prompt, "error": "invalid_prompt"})
            raise ProviderBlocked("provider request needs repair", infrastructure_seconds=17)

    session = BlockedSession([message("write-fixed")])
    monkeypatch.setattr(runner, "create_session", lambda *args: session)
    monkeypatch.setattr(runner, "DockerSandbox", lambda *args, **kwargs: sandbox)

    def forbidden_grade(*args: object) -> Grade:
        raise AssertionError("Blocked infrastructure cannot become a scored solution")

    monkeypatch.setattr(runner, "grade", forbidden_grade)
    plan = completion_plan(catalog)
    destination = tmp_path / "attempt"
    with httpx.Client() as client, pytest.raises(ProviderBlocked):
        runner.run_attempt(plan, plan.attempts[0], catalog, destination, "", client)
    assert not (destination / "result.json").exists()
    pending = json.loads((destination / "pending-state.json").read_text())
    assert pending["state"] == "provider-blocked"
    assert pending["infrastructure_seconds"] == 17
    assert (destination / "pending-workspace/solution.py").read_text() == "fixed"
    assert not (destination / "pending-workspace/runner.py").exists()
    assert pending["public_files"]["runner.py"]["state"] == "symlink"
    assert "DO_NOT_COPY" not in (destination / "pending-state.json").read_text()
    assert len(json.loads((destination / "provider.json").read_text())) == 2


@pytest.mark.integration
@pytest.mark.parametrize("language", ["c", "rust", "python", "javascript"])
def test_native_completion_build_accepts_reference_and_rejects_invalid_source(
    language: str,
) -> None:
    catalog = Catalog(Path("tasks"))
    variant = catalog.variant(f"ledger/{language}/descriptive")
    sandbox = DockerSandbox("langbench-runtime:pilot")
    accepted = grading.compile_submission(catalog, variant, catalog.reference(variant), sandbox)
    assert accepted.status == "exited" and accepted.exit_code == 0
    rejected = grading.compile_submission(catalog, variant, "syntax error {", sandbox)
    assert rejected.status == "exited" and rejected.exit_code != 0


@pytest.mark.integration
@pytest.mark.parametrize(
    ("language", "source"),
    [
        ("python", 'raise RuntimeError("syntax check must not execute this")\n'),
        ("javascript", 'throw new Error("syntax check must not execute this");\n'),
    ],
)
def test_interpreted_completion_gate_parses_without_running_module_body(
    language: str, source: str
) -> None:
    catalog = Catalog(Path("tasks"))
    variant = catalog.variant(f"ledger/{language}/descriptive")
    result = grading.compile_submission(
        catalog, variant, source, DockerSandbox("langbench-runtime:pilot")
    )
    assert result.status == "exited" and result.exit_code == 0
