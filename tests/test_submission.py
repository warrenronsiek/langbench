# @feature execution
# @spec docs/features/execution.md
"""Public source-review context and feedback cannot include evaluator-only cases."""

import json
from pathlib import Path
from shutil import copytree

import pytest

from langbench.catalog.store import Catalog


def public_catalog(tmp_path: Path) -> Catalog:
    root = tmp_path / "catalog"
    copytree(Path("tasks/ledger"), root / "ledger")
    path = root / "ledger/task.json"
    task = json.loads(path.read_text())
    task["cases"][0]["stdin"] = "EVALUATOR_ONLY_INPUT"
    task["cases"][0]["stdout"] = "EVALUATOR_ONLY_ANSWER"
    task["examples"] = [
        {
            "id": "public-example",
            "kind": "regression",
            "requirement": "Visible example",
            "stdin": "VISIBLE_INPUT",
            "stdout": "VISIBLE_ANSWER",
        }
    ]
    path.write_text(json.dumps(task))
    return Catalog(root)


def test_public_packet_contains_complete_public_files_and_no_hidden_cases(tmp_path: Path) -> None:
    from langbench.execution.submission import source_packet

    catalog = public_catalog(tmp_path)
    variant = catalog.variant("ledger/python/descriptive")
    workspace = tmp_path / "work"
    catalog.materialize(variant, workspace)
    (workspace / "unrelated-secret.txt").write_text("UNRELATED_SECRET")
    packet = source_packet(catalog, variant, workspace)
    assert "VISIBLE_INPUT" in packet and "VISIBLE_ANSWER" in packet
    assert "EVALUATOR_ONLY" not in packet and "UNRELATED_SECRET" not in packet
    decoded = json.loads(packet)
    assert decoded["editable_file"] == "solution.py"
    files = {item["path"]: item["content"] for item in decoded["files"]}
    assert set(files) == {"TASK.md", "solution.py", "runner.py", "public-tests.json"}
    assert files["solution.py"] == (workspace / "solution.py").read_text()


def test_public_feedback_executes_only_visible_examples(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from langbench.execution.sandbox import CommandResult, DockerSandbox
    from langbench.execution.submission import public_feedback

    catalog = public_catalog(tmp_path)
    variant = catalog.variant("ledger/python/descriptive")
    commands: list[str | None] = []

    def run(
        self: DockerSandbox,
        workspace: Path,
        command: str,
        stdin: str | None = None,
        timeout: float = 10,
    ) -> CommandResult:
        commands.append(stdin)
        assert (workspace / "solution.py").read_text() == "submitted source"
        return CommandResult(
            status="exited", exit_code=0, stdout="VISIBLE_ANSWER\n", stderr="", seconds=0
        )

    monkeypatch.setattr(DockerSandbox, "run", run)
    sandbox = object.__new__(DockerSandbox)
    feedback = public_feedback(catalog, variant, "submitted source", sandbox)
    assert feedback.success
    assert len(feedback.cases) == 1
    assert commands[-1] == "VISIBLE_INPUT\n"
    assert "EVALUATOR_ONLY" not in feedback.model_dump_json()


def test_source_protocol_requires_explicit_public_examples(tmp_path: Path) -> None:
    from langbench.execution.submission import source_packet

    catalog = Catalog(Path("tasks"))
    variant = catalog.variant("ledger/python/descriptive")
    workspace = tmp_path / "work"
    catalog.materialize(variant, workspace)
    with pytest.raises(ValueError, match="public examples"):
        source_packet(catalog, variant, workspace)
