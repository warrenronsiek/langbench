# @feature experiments
# @spec docs/features/experiments.md
# @boundary Scripted model answers exercise the edit JSON boundary without providers.
"""Edit revisions preserve full application proof and use only public feedback."""

import hashlib
import json
from pathlib import Path
from shutil import copytree

import httpx
import pytest

from langbench.catalog.store import Catalog
from langbench.execution.grading import Grade
from langbench.experiments import runner
from langbench.experiments.plan import ExperimentConfig, freeze
from langbench.providers.api import Purpose, ToolResult, Turn


def command_grade() -> Grade:
    command = dict(status="exited", exit_code=0, stdout="", stderr="", seconds=0)
    return Grade.model_validate(
        dict(
            build=command,
            execution=command,
            protocol_error=None,
            cases=[
                dict(
                    id="public",
                    kind="feature",
                    requirement="public",
                    expected="visible",
                    actual="visible",
                    passed=True,
                )
            ],
        )
    )


@pytest.mark.parametrize("bad_round", [None, 0, 1])
def test_edit_runner_keeps_three_public_rounds_and_fails_closed_on_invalid_edits(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, bad_round: int | None
) -> None:
    config = ExperimentConfig.model_validate(
        dict(
            name="edits-test",
            interaction="source-edits",
            repetitions=1,
            variants=["ledger/python/descriptive"],
            models={"probe": dict(provider="responses", model="fake")},
            budget=dict(
                max_turns=3, max_seconds=600, runtime_output_bytes=1048576, program_seconds=30
            ),
        )
    )
    catalog_root = tmp_path / "catalog"
    copytree(Path("tasks/ledger"), catalog_root / "ledger")
    task_path = catalog_root / "ledger/task.json"
    task = json.loads(task_path.read_text())
    task["examples"] = [
        dict(
            id="public",
            kind="feature",
            requirement="public",
            stdin="PUBLIC_ONLY",
            stdout="VISIBLE_OUTPUT",
        )
    ]
    task_path.write_text(json.dumps(task))
    catalog = Catalog(catalog_root)
    variant = catalog.variant(config.variants[0])
    original = (catalog.directory(variant) / "starter" / variant.source).read_bytes().decode()
    plan = freeze(config, catalog, "sha256:mock")
    prompts: list[str] = []
    public_sources: list[str] = []
    final_sources: list[str] = []
    answers = [
        json.dumps(dict(edits=[dict(old=original, new="first\r\n")])),
        json.dumps(dict(edits=[dict(old="first", new="second")])),
        '{"edits":[]}',
    ]
    if bad_round is not None:
        answers[bad_round] = '{"edits":[{"old":"missing anchor","new":"wrong"}]}'

    class EditSession:
        trace: list[object] = []
        closed = False

        def turn(
            self,
            prompt: str,
            results: tuple[ToolResult, ...],
            max_output: int | None,
            timeout: float,
        ) -> Turn:
            assert results == () and 590 < timeout <= 600
            index = len(prompts)
            prompts.append(prompt)
            self.trace.append(dict(request=prompt, response=answers[index]))
            return Turn(
                text=answers[index],
                calls=(),
                usage=None,
                model="fake",
                stop="complete",
                termination="complete",
            )

        def close(self) -> None:
            self.closed = True

    session = EditSession()

    def factory(*arguments: object) -> EditSession:
        assert arguments[-1] == Purpose.SUBMIT_EDITS
        return session

    def public(*arguments: object) -> Grade:
        assert arguments[4] == 30
        source = arguments[2]
        assert isinstance(source, str)
        public_sources.append(source)
        return command_grade()

    def hidden(*arguments: object) -> Grade:
        assert arguments[4] == 30
        source = arguments[2]
        assert isinstance(source, str)
        final_sources.append(source)
        return command_grade().model_copy(update={"protocol_error": "HIDDEN_ONLY"})

    monkeypatch.setattr(runner, "create_session", factory)
    grading_sandbox = object()

    def sandbox(image: str, output_limit: int) -> object:
        assert image == plan.image and output_limit == 1048576
        return grading_sandbox

    monkeypatch.setattr(runner, "DockerSandbox", sandbox)
    monkeypatch.setattr(runner, "public_feedback", public)
    monkeypatch.setattr(runner, "grade", hidden)
    destination = tmp_path / "attempt"
    with httpx.Client(transport=httpx.MockTransport(lambda _: httpx.Response(500))) as client:
        result = runner.run_attempt(plan, plan.attempts[0], catalog, destination, "", client)
    assert session.closed and result.tool_calls == 0
    assert all("HIDDEN_ONLY" not in prompt for prompt in prompts)
    initial = json.loads(prompts[0])
    assert "exactly once" in initial["edit_instructions"]
    assert "no tools" in initial["edit_instructions"]
    if bad_round is None:
        assert public_sources == ["first\r\n", "second\r\n", "second\r\n"]
        assert result.status == "completed" and final_sources == ["second\r\n"]
        assert (destination / "submission.txt").read_bytes() == b"second\r\n"
        assert len(prompts) == 3
        for index, source in enumerate(public_sources, 1):
            revision = destination / "revisions" / str(index)
            assert (revision / "edits.json").read_bytes() == answers[index - 1].encode()
            assert (revision / "source.txt").read_bytes() == source.encode()
            assert (revision / "source.sha256").read_text().strip() == hashlib.sha256(
                source.encode()
            ).hexdigest()
            assert (revision / "public-grade.json").exists()
        feedback = json.loads(prompts[1])
        assert set(feedback) == {"public_feedback", "applied_source_sha256", "instruction"}
    else:
        assert result.status == "submission_error" and result.grade is None
        assert result.source_digest is None and final_sources == []
        assert len(public_sources) == bad_round
        failed = destination / "revisions" / str(bad_round + 1)
        assert (failed / "edits.json").read_text() == answers[bad_round]
        assert not (failed / "source.txt").exists()
