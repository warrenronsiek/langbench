# @feature experiments
# @spec docs/features/experiments.md
# @boundary A scripted provider supplies exact edit JSON; all specimen execution uses real Docker.
"""Integration regression coverage of three edit rounds and one final hidden grade."""

import hashlib
import json
from pathlib import Path
from typing import cast

import httpx
import pytest
from pydantic import JsonValue

import langbench.experiments.runner as runner
from langbench.catalog.models import Case, Language, Naming, Task, Variant
from langbench.catalog.store import Catalog
from langbench.execution.grading import Grade, grade
from langbench.execution.sandbox import DockerSandbox
from langbench.execution.submission import SourceEditsPacket, public_feedback
from langbench.experiments.plan import ExperimentConfig, freeze
from langbench.providers.api import ModelConfig, Purpose, ToolResult, Turn, Usage


@pytest.mark.integration
def test_docker_edit_rounds_keep_all_public_feedback_before_one_hidden_grade(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    original = "def solve(text):\n    value = int(text)\n    return value\n"
    first = original.replace("return value", "return value + 1")
    final = first.replace("return value + 1", "return value * 2")
    sources = (first, final, final)
    answers = (
        '{ "edits" : [{ "old" : "return value", "new" : "return value + 1" }] }\n',
        '{"edits":[{"old":"return value + 1","new":"return value * 2"}]}\n',
        '{"edits":[]}\n',
    )
    trusted_runner = (
        "import sys\n"
        "from solution import solve\n"
        "for line in sys.stdin:\n"
        "    print(solve(line.rstrip('\\n')))\n"
    )
    task = Task(
        id="edit-docker",
        title="Double one integer",
        cases=(
            Case(
                id="evaluator-only-case",
                kind="feature",
                requirement="EVALUATOR_ONLY_REQUIREMENT",
                stdin="123456789",
                stdout="246913578",
            ),
        ),
        examples=(
            Case(
                id="public-example",
                kind="feature",
                requirement="Double the input integer",
                stdin="3",
                stdout="6",
            ),
        ),
    )
    variant = Variant(
        task=task.id,
        language=Language.PYTHON,
        naming=Naming.DESCRIPTIVE,
        source="solution.py",
        build="python3 -m py_compile solution.py runner.py",
        run="python3 runner.py",
    )
    root = tmp_path / "catalog"
    task_directory = root / task.id
    variant_directory = task_directory / "variants/python/descriptive"
    starter = variant_directory / "starter"
    starter.mkdir(parents=True)
    (task_directory / "task.json").write_text(task.model_dump_json())
    (task_directory / "contract.md").write_text(
        "For every input line containing one integer, return twice that integer. "
        "Each line is independent. Edit only solution.py.\n"
    )
    (variant_directory / "variant.json").write_text(variant.model_dump_json())
    (starter / "solution.py").write_text(original)
    (starter / "runner.py").write_text(trusted_runner)
    catalog = Catalog(root)
    config = ExperimentConfig.model_validate(
        {
            "name": "edit-docker-regression",
            "interaction": "source-edits",
            "variants": [variant.id],
            "repetitions": 1,
            "models": {"probe": {"provider": "responses", "model": "scripted-not-a-model"}},
            "budget": {"max_turns": 3, "max_seconds": 600, "program_seconds": 30},
        }
    )
    image = DockerSandbox("langbench-runtime:pilot").image
    plan = freeze(config, catalog, image)
    prompts: list[str] = []
    public_grades: list[Grade] = []
    hidden_grades: list[Grade] = []
    events: list[str] = []

    class EditSession:
        def __init__(self) -> None:
            self.trace: list[dict[str, str]] = []
            self.closed = False

        def turn(
            self,
            prompt: str,
            results: tuple[ToolResult, ...],
            max_output: int | None,
            timeout: float,
        ) -> Turn:
            assert results == (), "edit transport must expose no shell tools or results"
            assert max_output == config.budget.max_output_tokens
            assert 0 < timeout <= config.budget.max_seconds
            index = len(prompts)
            assert index < 3
            assert len(public_grades) == index
            assert hidden_grades == [], "hidden grading must follow every provider turn"
            if index == 0:
                packet = SourceEditsPacket.model_validate_json(prompt)
                files = {item.path: item.content for item in packet.files}
                assert packet.editable_file == "solution.py"
                assert set(files) == {"TASK.md", "public-tests.json", "runner.py", "solution.py"}
                assert files["solution.py"] == original
                assert files["runner.py"] == trusted_runner
                assert "no tools" in packet.edit_instructions
            else:
                feedback = cast(dict[str, JsonValue], json.loads(prompt))
                assert set(feedback) == {"public_feedback", "applied_source_sha256", "instruction"}
                assert Grade.model_validate(feedback["public_feedback"]) == public_grades[-1]
                assert (
                    feedback["applied_source_sha256"]
                    == hashlib.sha256(sources[index - 1].encode()).hexdigest()
                )
            prompts.append(prompt)
            events.append(f"turn-{index + 1}")
            self.trace.append({"prompt": prompt, "response": answers[index]})
            return Turn(
                text=answers[index],
                calls=(),
                usage=Usage(input=10, output=5),
                model="scripted-not-a-model",
                stop="completed",
                termination="complete",
            )

        def close(self) -> None:
            self.closed = True

    session = EditSession()

    def factory(
        model: ModelConfig,
        key: str,
        client: httpx.Client,
        purpose: Purpose = Purpose.IMPLEMENT,
    ) -> EditSession:
        assert model == config.models["probe"]
        assert key == ""
        assert purpose == Purpose.SUBMIT_EDITS
        return session

    def real_public(
        actual_catalog: Catalog,
        actual_variant: Variant,
        source: str,
        sandbox: DockerSandbox,
        execution_seconds: float = 10,
    ) -> Grade:
        assert execution_seconds == 30
        index = len(public_grades)
        assert len(prompts) == index + 1
        assert source == sources[index]
        assert hidden_grades == []
        observed = public_feedback(
            actual_catalog, actual_variant, source, sandbox, execution_seconds
        )
        public_grades.append(observed)
        events.append(f"public-{index + 1}")
        return observed

    def real_hidden(
        actual_catalog: Catalog,
        actual_variant: Variant,
        source: str,
        sandbox: DockerSandbox,
        execution_seconds: float = 10,
    ) -> Grade:
        assert execution_seconds == 30
        assert len(prompts) == len(public_grades) == 3
        assert hidden_grades == []
        assert source == final
        observed = grade(actual_catalog, actual_variant, source, sandbox, execution_seconds)
        hidden_grades.append(observed)
        events.append("hidden-final")
        return observed

    def forbidden_http(request: httpx.Request) -> httpx.Response:
        raise AssertionError("the scripted provider must not make any HTTP request")

    monkeypatch.setattr(runner, "create_session", factory)
    monkeypatch.setattr(runner, "public_feedback", real_public)
    monkeypatch.setattr(runner, "grade", real_hidden)
    destination = tmp_path / "attempt"
    with httpx.Client(transport=httpx.MockTransport(forbidden_http)) as client:
        result = runner.run_attempt(plan, plan.attempts[0], catalog, destination, "", client)

    assert result.status == "completed", result.error
    assert session.closed
    assert result.image == image and image.startswith("sha256:")
    assert result.tool_calls == 0 and all(turn.calls == () for turn in result.turns)
    assert len(prompts) == len(result.turns) == 3
    assert [observed.success for observed in public_grades] == [False, True, True]
    assert events == [
        "turn-1",
        "public-1",
        "turn-2",
        "public-2",
        "turn-3",
        "public-3",
        "hidden-final",
    ]
    assert len(hidden_grades) == 1 and result.grade == hidden_grades[0]
    assert result.grade is not None and result.grade.success
    assert result.grade.cases[0].id == "evaluator-only-case"
    assert result.grade.cases[0].actual == "246913578"
    assert result.total_tokens == 45
    assert result.prompt_digest == hashlib.sha256(prompts[0].encode()).hexdigest()
    assert result.source_digest == hashlib.sha256(final.encode()).hexdigest()
    assert (destination / "submission.txt").read_bytes() == final.encode()
    assert (destination / "prompt.txt").read_bytes() == prompts[0].encode()
    assert (starter / "runner.py").read_bytes() == trusted_runner.encode()
    assert not (destination / "tools.json").exists()
    for index, source in enumerate(sources, 1):
        revision = destination / "revisions" / str(index)
        assert (revision / "edits.json").read_bytes() == answers[index - 1].encode()
        assert (revision / "source.txt").read_bytes() == source.encode()
        assert (revision / "source.sha256").read_text() == hashlib.sha256(
            source.encode()
        ).hexdigest() + "\n"
        assert (revision / "prompt.txt").read_bytes() == prompts[index - 1].encode()
        observed = Grade.model_validate_json((revision / "public-grade.json").read_bytes())
        assert observed == public_grades[index - 1]
        assert observed.build.status == "exited" and observed.build.exit_code == 0
        assert observed.execution is not None and observed.execution.status == "exited"
        assert observed.execution.exit_code == 0
        assert observed.protocol_error is None
        assert [case.id for case in observed.cases] == ["public-example"]
        assert observed.cases[0].actual == ("4" if index == 1 else "6")
        for hidden_text in (
            "evaluator-only-case",
            "EVALUATOR_ONLY_REQUIREMENT",
            "123456789",
            "246913578",
        ):
            assert hidden_text not in prompts[index - 1]
            assert hidden_text not in observed.model_dump_json()
