# @feature experiments
# @spec docs/features/experiments.md
# @boundary Shared local fixture builds sealed checkpoints with MockTransport only.
import hashlib
import json
from pathlib import Path
from shutil import copytree

import httpx

from langbench.catalog.store import Catalog
from langbench.execution.sandbox import CommandResult
from langbench.execution.workspace import WorkspaceEditor
from langbench.experiments.continuation import FileBinding
from langbench.experiments.plan import Budget, ExperimentConfig, freeze
from langbench.experiments.restoration import (
    CompilationCheck,
    PendingAttempt,
    PendingPublicFile,
    RestorationFile,
)
from langbench.providers.api import (
    ModelConfig,
    OpenRouterRouting,
    ProviderSession,
    Purpose,
    ToolResult,
    Turn,
)
from langbench.providers.recovery import RecoveryPolicy
from scripts.source_control_restore import (
    CheckpointBinding,
    CheckpointManifest,
)


def sealed_checkpoint(
    tmp_path: Path, checked: bool, empty: bool
) -> tuple[CheckpointBinding, Catalog, FileBinding]:
    catalog = Catalog(Path("catalogs/source-control-v1"))
    config = ExperimentConfig(
        name="restore-file-tools",
        interaction="workspace-edit",
        completion="compile-gated" if checked else "model-stop",
        repetitions=8,
        models={
            "probe": ModelConfig(
                provider="responses",
                model="probe",
                endpoint="https://openrouter.ai/api/v1/responses",
                openrouter=OpenRouterRouting(only=("mock",)),
                recovery=RecoveryPolicy(),
            )
        },
        variants=("cs-ledger/python/plain",),
        budget=Budget(max_turns=4, max_output_tokens=40, max_reported_tokens=50, max_seconds=20),
    )
    plan = freeze(config, catalog, "sha256:fixture")
    plan_path = tmp_path / "plan.json"
    plan_path.write_text(plan.model_dump_json())
    variant = catalog.variant(plan.attempts[0].variant)
    folder = tmp_path / "sealed"
    folder.mkdir()
    public = folder / "pending-workspace"
    catalog.materialize(variant, public)
    editor = WorkspaceEditor(public, variant.source, config.budget.runtime_output_bytes)
    initial = "Implement the change in TASK.md. The complete public module is in /work."
    (folder / "prompt.txt").write_text(initial)
    responses = [
        dict(
            model="probe",
            status="completed",
            output=[
                dict(
                    type="function_call",
                    call_id="write-1",
                    name="write_solution",
                    arguments=json.dumps({"source": "captured source"}),
                )
            ],
            usage={"input_tokens": 10, "output_tokens": 5},
        )
    ]
    if checked:
        responses.append(
            dict(
                model="probe",
                status="completed",
                output=[],
                usage={"input_tokens": 10, "output_tokens": 5},
            )
        )
    captured = []

    def answer(request: httpx.Request) -> httpx.Response:
        captured.append(json.loads(request.content))
        return httpx.Response(200, json=responses[len(captured) - 1])

    turns: list[Turn] = []
    tools, checks = [], []
    prompt = initial
    results: tuple[ToolResult, ...] = ()
    with httpx.Client(transport=httpx.MockTransport(answer)) as client:
        session = ProviderSession(config.models["probe"], "", client, Purpose.EDIT_WORKSPACE)
        if not empty:
            for _ in responses:
                turn = session.turn(prompt, results, min(40, 50 - len(turns) * 15), 100)
                turns.append(turn)
                prompt, results = "", ()
                for call in turn.calls:
                    output = editor.perform(call.name, call.command)
                    tools.append(dict(id=call.id, command=call.command, output=output))
                    results = (ToolResult(id=call.id, output=output),)
                if not turn.calls:
                    source = (public / variant.source).read_bytes()
                    build = CommandResult(
                        status="exited",
                        exit_code=1,
                        stdout="",
                        stderr="synthetic compiler error",
                        seconds=0,
                    )
                    prompt = json.dumps(
                        dict(
                            compilation_feedback=dict(
                                build=build.model_dump(mode="json"),
                                source_sha256=hashlib.sha256(source).hexdigest(),
                            ),
                            instruction=(
                                "Completion is blocked: this revision did not pass its compiler or "
                                "syntax check. Fix the source and submit again. "
                                "This checks buildability "
                                "only; no behavioral tests or correctness verdict were supplied."
                            ),
                        )
                    )
                    checks.append(
                        CompilationCheck(
                            after_turn=len(turns),
                            source_sha256=hashlib.sha256(source).hexdigest(),
                            build=build,
                            feedback=prompt,
                        )
                    )
                    target = folder / "compilation/1"
                    target.mkdir(parents=True)
                    (target / "source.txt").write_bytes(source)
                    (target / "build.json").write_text(build.model_dump_json())
        trace = session.trace
    (folder / "turns.json").write_text(json.dumps([turn.model_dump(mode="json") for turn in turns]))
    (folder / "tools.json").write_text(json.dumps(tools))
    (folder / "provider.json").write_text(json.dumps(trace))
    if checks:
        (folder / "compilation-checks.json").write_text(
            json.dumps([c.model_dump(mode="json") for c in checks])
        )
    pending = PendingAttempt(
        attempt=plan.attempts[0],
        started_at="2026-11-24T00:00:00Z",
        image=plan.image,
        catalog_digest=plan.catalog_digest,
        harness_digest=plan.harness_digest,
        reason="provider recovery cancelled",
        next_prompt=prompt,
        tool_results=results,
        implementation_seconds=12,
        infrastructure_seconds=30,
        compilation_checks=tuple(checks),
        public_files={
            str(path.relative_to(public)): PendingPublicFile(
                state="saved", detail=hashlib.sha256(path.read_bytes()).hexdigest()
            )
            for path in public.rglob("*")
            if path.is_file()
        },
    )
    if "public-tests.json" not in pending.public_files:
        pending = pending.model_copy(
            update={
                "public_files": {
                    **pending.public_files,
                    "public-tests.json": PendingPublicFile(state="unavailable", detail="Missing"),
                }
            }
        )
    (folder / "pending-state.json").write_text(pending.model_dump_json())
    bindings = []
    for index, attempt in enumerate(plan.attempts):
        parent = folder if index == 0 else tmp_path / f"sealed-{index}"
        if index:
            copytree(folder, parent)
            (parent / "pending-state.json").write_text(
                pending.model_copy(update={"attempt": attempt}).model_dump_json()
            )
        bindings.append(
            CheckpointBinding(
                plan=plan_path,
                plan_sha256=hashlib.sha256(plan_path.read_bytes()).hexdigest(),
                parent_directory=parent,
                attempt_id=attempt.id,
                files=tuple(
                    RestorationFile(
                        path=str(path.relative_to(parent)),
                        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                        bytes=path.stat().st_size,
                    )
                    for path in sorted(parent.rglob("*"))
                    if path.is_file()
                ),
            )
        )
    binding = bindings[0]
    from scripts import source_control_restore

    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(
        CheckpointManifest(
            base_harness_digest=plan.harness_digest,
            adapter_sha256=hashlib.sha256(
                Path(source_control_restore.__file__).read_bytes()
            ).hexdigest(),
            checkpoints=tuple(bindings),
        ).model_dump_json()
    )
    return binding, catalog, FileBinding.capture(manifest_path)
