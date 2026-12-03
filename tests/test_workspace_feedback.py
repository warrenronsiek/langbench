# @feature experiments
# @spec docs/features/experiments.md
# @boundary Recorded Responses fixtures exercise the real tool and feedback protocol.
import json
from pathlib import Path
from typing import Literal

import httpx
import pytest

from langbench.catalog.store import Catalog
from langbench.execution.grading import Grade
from langbench.execution.sandbox import CommandResult
from langbench.execution.workspace import WorkspaceEditor
from langbench.experiments import runner
from langbench.experiments.matrix import cells
from langbench.experiments.plan import ExperimentConfig, freeze


def test_workspace_read_can_report_a_character_larger_than_its_cap(tmp_path: Path) -> None:
    (tmp_path / "solution.py").write_text("é")
    editor = WorkspaceEditor(tmp_path, "solution.py", 1)
    result = json.loads(editor.perform("read_file", '{"path":"solution.py","offset":0}'))
    assert "error" in result


@pytest.mark.parametrize("completion", ["model-stop", "compile-gated"])
def test_workspace_tools_and_feedback_arms(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    completion: Literal["model-stop", "compile-gated"],
) -> None:
    catalog = Catalog(Path("tasks"))
    config = ExperimentConfig.model_validate(
        {
            "name": "workspace-feedback-test",
            "interaction": "workspace-edit",
            "completion": completion,
            "models": {"fixture": {"provider": "responses", "model": "fixture"}},
            "repetitions": 1,
            "variants": ["ledger/python/descriptive"],
        }
    )
    plan = freeze(config, catalog, "sha256:fixture")
    assert cells(plan, catalog)[0].feedback == (
        "file-operations-only" if completion == "model-stop" else "compiler-only-completion-gate"
    )
    requests: list[bytes] = []
    checks: list[str] = []
    grades: list[str] = []

    class NoShell:
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass

        def run(self, *args: object, **kwargs: object) -> None:
            pytest.fail("workspace tool executed a command")

    def compile_source(*args: object) -> CommandResult:
        assert completion == "compile-gated"
        source = args[2]
        assert isinstance(source, str)
        checks.append(source)
        return CommandResult(
            status="exited",
            exit_code=1 if source.startswith("broken") else 0,
            stdout="",
            stderr="diagnostic" if source.startswith("broken") else "",
            seconds=0,
        )

    def grade_source(*args: object) -> Grade:
        source = args[2]
        assert isinstance(source, str)
        grades.append(source)
        build = CommandResult(status="exited", exit_code=0, stdout="", stderr="", seconds=0)
        return Grade(build=build, execution=None, cases=(), protocol_error="EVALUATOR_ONLY")

    actions: list[tuple[str, dict[str, str | int]] | None] = [
        ("list_files", {}),
        ("read_file", {"path": "../task.json", "offset": 0}),
        ("shell", {"command": "python3 -m py_compile solution.py"}),
        ("write_solution", {"source": "broken\r\n"}),
        None,
        ("replace_text", {"old": "broken", "new": "fixed"}),
        None,
    ]

    def respond(request: httpx.Request) -> httpx.Response:
        index = len(requests)
        requests.append(request.content)
        body = json.loads(request.content)
        assert {t["name"] for t in body["tools"]} == {
            "list_files",
            "read_file",
            "write_solution",
            "replace_text",
        }
        assert b"EVALUATOR_ONLY" not in request.content
        if index == 1:
            assert "TASK.md" in body["input"][-1]["output"]
        if index == 2:
            assert "not a public file" in body["input"][-1]["output"]
        if index == 5:
            assert "compilation_feedback" in body["input"][-1]["content"]
            assert "diagnostic" in body["input"][-1]["content"]
        action = actions[index]
        output = (
            {"type": "message", "content": [{"type": "output_text", "text": "done"}]}
            if action is None
            else {
                "type": "function_call",
                "call_id": str(index),
                "name": action[0],
                "arguments": json.dumps(action[1]),
            }
        )
        return httpx.Response(
            200, json={"status": "completed", "model": "fixture", "output": [output]}
        )

    monkeypatch.setattr(runner, "DockerSandbox", NoShell)
    monkeypatch.setattr(runner, "compile_submission", compile_source)
    monkeypatch.setattr(runner, "grade", grade_source)
    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        result = runner.run_attempt(
            plan, plan.attempts[0], catalog, tmp_path / "attempt", "", client
        )

    assert result.status == "completed"
    assert checks == ([] if completion == "model-stop" else ["broken\r\n", "fixed\r\n"])
    assert grades == (["broken\r\n"] if completion == "model-stop" else ["fixed\r\n"])
    assert (tmp_path / "attempt" / "submission.txt").read_bytes() == grades[0].encode()
    assert len(requests) == (5 if completion == "model-stop" else 7)
    assert len(result.compilation_checks) == len(checks)
