# @feature experiments
# @feature execution
# @spec docs/features/experiments.md
# @spec docs/features/execution.md
# @boundary Synthetic checkpoints and scripted sessions; candidate code executes only in Docker.
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest
from pydantic import JsonValue

from langbench.catalog.store import Catalog
from langbench.execution.sandbox import CommandResult
from langbench.experiments import runner
from langbench.experiments.plan import Attempt, ExperimentConfig, Plan, freeze
from langbench.experiments.restoration import AttemptRestoration, RestorationFile, load_restoration
from langbench.providers.api import ToolCall, ToolResult, Turn, Usage
from langbench.providers.session import SessionGroup


def checkpoint(
    tmp_path: Path,
    turns: int = 2,
    max_turns: int = 3,
    catalog: Catalog | None = None,
    variant_id: str = "ledger/python/descriptive",
    max_seconds: float = 20,
    image: str = "sha256:mock",
) -> tuple[Catalog, Plan, AttemptRestoration, Path]:
    from langbench.providers.api import OPENROUTER_SHELL_SCHEMA, SYSTEM_PROMPT, TOOL_DESCRIPTION

    catalog = catalog or Catalog(Path("tasks"))
    config = ExperimentConfig.model_validate(
        {
            "name": "restore-parent",
            "interaction": "agentic-shell",
            "completion": "compile-gated",
            "models": {
                "probe": {
                    "provider": "responses",
                    "model": "scripted",
                    "endpoint": "https://openrouter.ai/api/v1/responses",
                    "openrouter": {"only": ["test"]},
                    "recovery": {"strategy": "until-success"},
                }
            },
            "variants": [variant_id],
            "repetitions": 1,
            "budget": {
                "max_turns": max_turns,
                "max_seconds": max_seconds,
                "max_reported_tokens": 1000,
                "max_output_tokens": 800,
            },
        }
    )
    parent = freeze(config, catalog, image)
    child = freeze(config.model_copy(update={"name": "restore-child"}), catalog, parent.image)
    parent_plan = tmp_path / "parent-plan.json"
    parent_plan.write_text(parent.model_dump_json(indent=2))
    directory = tmp_path / "parent"
    directory.mkdir()
    variant = catalog.variant(parent.attempts[0].variant)
    workspace = directory / "pending-workspace"
    catalog.materialize(variant, workspace)
    (workspace / variant.source).write_text("broken captured source")
    initial = "Implement the change in TASK.md. The complete public module is in /work."
    (directory / "prompt.txt").write_text(initial)
    inputs: list[JsonValue] = [{"role": "user", "content": initial}]
    trace, accepted, tools = [], [], []
    routing = parent.config.models["probe"].openrouter
    assert routing is not None

    def wire(items: list[JsonValue], cap: int) -> dict[str, JsonValue]:
        return {
            "model": "scripted",
            "instructions": SYSTEM_PROMPT,
            "input": list(items),
            "store": False,
            "max_output_tokens": cap,
            "provider": routing.model_dump(mode="json"),
            "tools": [
                {
                    "type": "function",
                    "name": "shell",
                    "strict": True,
                    "description": TOOL_DESCRIPTION,
                    "parameters": OPENROUTER_SHELL_SCHEMA,
                }
            ],
        }

    for index in range(turns):
        call = ToolCall(id=f"old-{index}", name="shell", command="NEVER_REPLAY_OLD_TOOL")
        turn = Turn(
            text="",
            calls=(call,),
            usage=Usage(input=200, output=50),
            model="scripted",
            stop="completed",
            termination="tool_use",
            infrastructure_seconds=10,
        )
        output: list[JsonValue] = [
            {
                "type": "function_call",
                "call_id": call.id,
                "name": "shell",
                "arguments": json.dumps({"command": call.command}),
            }
        ]
        request = wire(inputs, min(800, 1000 - index * 250))
        trace.append(
            {
                "request": request,
                "status_code": 200,
                "response": {
                    "model": "scripted",
                    "status": "completed",
                    "output": output,
                    "usage": {"input_tokens": 200, "output_tokens": 50},
                },
            }
        )
        accepted.append(turn.model_dump(mode="json"))
        tool = {"id": call.id, "command": call.command, "output": "old-output"}
        tools.append(tool)
        inputs.extend(output)
        inputs.append(
            {"type": "function_call_output", "call_id": call.id, "output": tool["output"]}
        )
    # A late success is retained raw but its action must never be promoted or replayed.
    trace.append(
        {
            "request": wire(inputs, min(800, 1000 - turns * 250)),
            "status_code": 200,
            "response": {
                "model": "scripted",
                "status": "completed",
                "output": [
                    {
                        "type": "function_call",
                        "call_id": "RETIRED_CALL",
                        "name": "shell",
                        "arguments": '{"command":"DO_NOT_EXECUTE"}',
                    }
                ],
            },
        }
    )
    for name, value in [("turns.json", accepted), ("tools.json", tools), ("provider.json", trace)]:
        (directory / name).write_text(json.dumps(value))
    public = {
        str(p.relative_to(workspace)): {
            "state": "saved",
            "detail": hashlib.sha256(p.read_bytes()).hexdigest(),
        }
        for p in workspace.rglob("*")
        if p.is_file()
    }
    (directory / "pending-state.json").write_text(
        json.dumps(
            {
                "state": "provider-blocked",
                "attempt": parent.attempts[0].model_dump(mode="json"),
                "started_at": "2026-11-08T00:00:00Z",
                "image": parent.image,
                "catalog_digest": parent.catalog_digest,
                "harness_digest": parent.harness_digest,
                "reason": "provider recovery cancelled",
                "next_prompt": "",
                "tool_results": [{"id": tools[-1]["id"], "output": "old-output"}],
                "implementation_seconds": 18,
                "infrastructure_seconds": 100,
                "compilation_checks": [],
                "public_files": public,
            }
        )
    )
    evidence = tuple(
        RestorationFile(
            path=str(p.relative_to(directory)),
            bytes=p.stat().st_size,
            sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
        )
        for p in sorted(directory.rglob("*"))
        if p.is_file()
    )
    restored = load_restoration(
        parent_plan,
        directory,
        child,
        child.attempts[0],
        hashlib.sha256(parent_plan.read_bytes()).hexdigest(),
        evidence,
    )
    return catalog, child, restored, directory


def test_restoration_continues_exact_context_and_remaining_budget_without_tool_replay(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    catalog, plan, restored, parent = checkpoint(tmp_path)
    snapshots = {p: p.read_bytes() for p in parent.rglob("*") if p.is_file()}
    seen = []
    session = SimpleNamespace(trace=list(restored.provider.trace), close=lambda: None)

    def turn(prompt: str, results: tuple[ToolResult, ...], cap: int, timeout: float) -> Turn:
        seen.append((prompt, results, cap, timeout))
        clock[0] += 30
        session.trace.append({"new": "request"})
        return Turn(
            text="done",
            calls=(),
            usage=Usage(input=1, output=1),
            model="scripted",
            stop="completed",
            termination="complete",
            infrastructure_seconds=30,
        )

    session.turn = turn

    def factory(*args: object, **kwargs: object) -> SimpleNamespace:
        assert kwargs["resume"] == restored.provider
        return session

    monkeypatch.setattr(runner, "create_session", factory)
    monkeypatch.setattr(runner, "DockerSandbox", lambda *a, **k: object())
    # No native source execution: trusted fake build/grade distinguish source restoration.
    monkeypatch.setattr(
        runner,
        "compile_submission",
        lambda *args: CommandResult(status="exited", exit_code=0, stdout="", stderr="", seconds=0),
    )
    graded = []
    monkeypatch.setattr(runner, "grade", lambda c, v, source, *args: graded.append(source))
    clock = [1000.0]
    monkeypatch.setattr("langbench.experiments.runner.time.monotonic", lambda: clock[0])
    destination = tmp_path / "child"
    with httpx.Client() as client:
        result = runner.run_attempt(
            plan, plan.attempts[0], catalog, destination, "", client, restoration=restored
        )
    assert seen == [("", (), 500, 2)]
    assert len(result.turns) == 3 and result.known_tokens == 502
    assert result.tool_calls == 2 and result.implementation_seconds == 18
    assert result.infrastructure_seconds == 130 and graded == ["broken captured source"]
    assert result.attempt == plan.attempts[0] and result.attempt.id != restored.parent_attempt.id
    assert all(p.read_bytes() == value for p, value in snapshots.items())
    assert json.loads((destination / "provider.json").read_text())[:-1] == list(
        restored.provider.trace
    )
    receipt = json.loads((destination / "restoration.json").read_text())
    assert receipt["parent_attempt_id"] == restored.parent_attempt.id
    assert receipt["prefix_turns"] == 2


def test_loader_rejects_changed_public_capture_and_terminal_parent(tmp_path: Path) -> None:
    catalog, plan, restored, parent = checkpoint(tmp_path)
    from langbench.experiments.restoration import load_restoration

    (parent / "pending-workspace/solution.py").write_text("human repaired candidate")
    with pytest.raises(ValueError, match="approved|hash|bytes"):
        load_restoration(
            tmp_path / "parent-plan.json",
            parent,
            plan,
            plan.attempts[0],
            restored.parent_plan_sha256,
            restored.evidence,
        )
    (parent / "result.json").write_text("{}")
    with pytest.raises(ValueError, match="terminal"):
        load_restoration(
            tmp_path / "parent-plan.json",
            parent,
            plan,
            plan.attempts[0],
            restored.parent_plan_sha256,
            restored.evidence,
        )


def test_exhausted_prefix_never_gets_another_model_turn(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    catalog, plan, restored, _ = checkpoint(tmp_path, turns=3, max_turns=3)

    class ClosedSession:
        trace = list(restored.provider.trace)

        def close(self) -> None:
            pass

        def turn(self, *args: object) -> Turn:
            raise AssertionError("turn budget must not reset")

    monkeypatch.setattr(runner, "create_session", lambda *a, **k: ClosedSession())
    monkeypatch.setattr(runner, "DockerSandbox", lambda *a, **k: object())
    monkeypatch.setattr(runner, "grade", lambda *a: None)
    with httpx.Client() as client:
        result = runner.run_attempt(
            plan, plan.attempts[0], catalog, tmp_path / "child", "", client, restoration=restored
        )
    assert result.status == "budget_exhausted" and len(result.turns) == 3


def test_loader_rejects_normalized_usage_reset_even_without_a_pending_dispatch(
    tmp_path: Path,
) -> None:
    _, plan, restored, parent = checkpoint(tmp_path)
    path = parent / "provider.json"
    trace = json.loads(path.read_text())
    path.write_text(json.dumps(trace[:-1]))
    turns_path = parent / "turns.json"
    turns = json.loads(turns_path.read_text())
    turns[-1]["usage"]["input"] = 0
    turns_path.write_text(json.dumps(turns))
    evidence = tuple(
        RestorationFile(
            path=str(p.relative_to(parent)),
            bytes=p.stat().st_size,
            sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
        )
        for p in sorted(parent.rglob("*"))
        if p.is_file()
    )
    with pytest.raises(ValueError, match="usage"):
        load_restoration(
            tmp_path / "parent-plan.json",
            parent,
            plan,
            plan.attempts[0],
            restored.parent_plan_sha256,
            evidence,
        )


def test_batch_routes_one_restoration_through_its_existing_lifecycle(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from langbench.experiments import batch

    catalog, plan, restored, _ = checkpoint(tmp_path)
    invocations = []

    def execute(
        p: Plan,
        attempt: Attempt,
        c: Catalog,
        destination: Path,
        key: str,
        client: httpx.Client,
        session_group: SessionGroup | None = None,
        restoration: AttemptRestoration | None = None,
    ) -> runner.AttemptResult:
        invocations.append((attempt.id, restoration, session_group))
        return runner.AttemptResult(
            attempt=attempt,
            started_at="2026-11-08T00:00:00Z",
            image=p.image,
            catalog_digest=p.catalog_digest,
            harness_digest=p.harness_digest,
            prompt_digest="synthetic",
            source_digest=None,
            status="completed",
            error=None,
            turns=(),
            tool_calls=0,
            implementation_seconds=0,
            grade=None,
            total_tokens=None,
            cost_usd=None,
        )

    monkeypatch.setattr(batch, "run_attempt", execute)
    received: list[runner.AttemptResult] = []
    result = batch.run_batch(
        plan,
        plan.attempts,
        catalog,
        tmp_path / "batch",
        {"OPENROUTER_API_KEY": "unused"},
        received.append,
        restorations={plan.attempts[0].id: restored},
    )
    assert len(received) == len(result.results) == len(invocations) == 1
    assert invocations[0][1] == restored and invocations[0][2] is not None


@pytest.mark.integration
def test_docker_restores_broken_source_then_compiler_feedback_repairs_new_revision(
    tmp_path: Path,
) -> None:
    from langbench.execution.sandbox import DockerSandbox

    root = tmp_path / "catalog"
    task = root / "restore"
    starter = task / "variants/python/plain/starter"
    starter.mkdir(parents=True)
    (task / "contract.md").write_text("Increment the integer by one; preserve the interface.")
    (task / "task.json").write_text(
        json.dumps(
            {
                "id": "restore",
                "title": "Synthetic restore",
                "domain": "cs",
                "cases": [
                    {
                        "id": "zero",
                        "kind": "regression",
                        "requirement": "Increment",
                        "stdin": "0",
                        "stdout": "1",
                    },
                    {
                        "id": "four",
                        "kind": "feature",
                        "requirement": "Increment",
                        "stdin": "4",
                        "stdout": "5",
                    },
                ],
            }
        )
    )
    (starter.parent / "variant.json").write_text(
        json.dumps(
            {
                "task": "restore",
                "language": "python",
                "representation": "plain",
                "source": "solution.py",
                "build": "python3 -m py_compile solution.py runner.py",
                "run": "python3 runner.py",
            }
        )
    )
    (starter / "solution.py").write_text("def solve(s):\n return s\n")
    (starter / "runner.py").write_text(
        "import sys\nfrom solution import solve\n"
        "for line in sys.stdin:\n print(solve(line.strip()))\n"
    )
    catalog = Catalog(root)
    image = DockerSandbox("langbench-runtime:pilot").image
    catalog, plan, restored, _ = checkpoint(
        tmp_path,
        max_turns=6,
        catalog=catalog,
        variant_id="restore/python/plain",
        max_seconds=60,
        image=image,
    )
    requests: list[dict[str, JsonValue]] = []

    def respond(request: httpx.Request) -> httpx.Response:
        payload = json.loads(request.content)
        requests.append(payload)
        if len(requests) == 1:
            assert payload == restored.provider.request
            output = []
        elif len(requests) == 2:
            feedback = json.loads(payload["input"][-1]["content"])
            assert "SyntaxError" in feedback["compilation_feedback"]["build"]["stderr"]
            assert set(feedback) == {"compilation_feedback", "instruction"}
            output = [
                {
                    "type": "function_call",
                    "call_id": "new-repair",
                    "name": "shell",
                    "arguments": json.dumps(
                        {
                            "command": "cat > solution.py <<'PY'\ndef solve(s):\n"
                            " return str(int(s)+1)\nPY"
                        }
                    ),
                }
            ]
        else:
            output = []
        return httpx.Response(
            200,
            json={
                "model": "scripted",
                "status": "completed",
                "output": output,
                "usage": {"input_tokens": 1, "output_tokens": 1},
            },
        )

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        result = runner.run_attempt(
            plan,
            plan.attempts[0],
            catalog,
            tmp_path / "child",
            "synthetic",
            client,
            restoration=restored,
        )
    assert result.status == "completed" and result.grade is not None and result.grade.success
    assert len(requests) == 3 and len(result.turns) == 5 and result.tool_calls == 3
    assert [c.after_turn for c in result.compilation_checks] == [3, 5]
    assert (tmp_path / "child/compilation/1/source.txt").read_text() == "broken captured source"
    assert "return str(int(s)+1)" in (tmp_path / "child/compilation/2/source.txt").read_text()
