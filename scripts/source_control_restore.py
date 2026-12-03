# @feature experiments
# @spec docs/features/experiments.md
# @entrypoint load_workspace_restoration
# @entrypoint WorkspaceResumeSession
# @boundary Sealed checkpoints and an explicit adapter preserve frozen request context.
"""Validate and resume the eight paused file-editing checkpoints without replaying model work."""

import hashlib
import json
from collections.abc import Sequence
from pathlib import Path
from tempfile import TemporaryDirectory

import httpx
from pydantic import BaseModel, Field, JsonValue, TypeAdapter, model_validator

from langbench.catalog.models import Record
from langbench.catalog.store import Catalog
from langbench.execution.sandbox import CommandResult
from langbench.execution.workspace import WorkspaceEditor
from langbench.experiments.continuation import FileBinding
from langbench.experiments.plan import Plan, validate_plan
from langbench.experiments.restoration import (
    AttemptRestoration,
    CompilationCheck,
    PendingAttempt,
    RestorationFile,
    RestoredFile,
    SavedTool,
)
from langbench.providers.api import (
    ModelConfig,
    ProviderResumeState,
    ProviderSession,
    Purpose,
    ToolResult,
    Turn,
    WireUsage,
)
from langbench.providers.recovery import (
    ProviderBlocked,
    ProviderDeadline,
    ProviderRecovery,
    RecoveredResponse,
)


class CheckpointBinding(Record):
    plan: Path
    plan_sha256: str = Field(pattern="^[0-9a-f]{64}$")
    parent_directory: Path
    attempt_id: str
    files: tuple[RestorationFile, ...]


class CheckpointManifest(Record):
    base_harness_digest: str
    adapter_sha256: str
    checkpoints: tuple[CheckpointBinding, ...] = Field(min_length=8, max_length=8)

    @model_validator(mode="after")
    def distinct(self) -> "CheckpointManifest":
        if len({binding.attempt_id for binding in self.checkpoints}) != 8:
            raise ValueError("Eight distinct original checkpoint IDs are required")
        return self


class WorkspaceRestoration(AttemptRestoration):
    parent_checkpoint_path: Path
    checkpoint_manifest: FileBinding
    operational_adapter_sha256: str
    rejected_call_ids: tuple[str, ...]
    wire_known_tokens: int
    wire_unavailable_usage_requests: int
    buffered_response_index: int | None

    def receipt(self, plan: Plan, started_at: str) -> dict[str, JsonValue]:
        return {
            **super().receipt(plan, started_at),
            "parent_checkpoint_path": str(self.parent_checkpoint_path),
            "checkpoint_manifest_path": str(self.checkpoint_manifest.path),
            "checkpoint_manifest_sha256": self.checkpoint_manifest.sha256,
            "operational_adapter_sha256": self.operational_adapter_sha256,
            "base_harness_digest": plan.harness_digest,
            "original_logical_attempt_id": self.child_attempt.id,
            "prefix_wire_known_tokens": self.wire_known_tokens,
            "prefix_wire_unavailable_usage_requests": self.wire_unavailable_usage_requests,
            "buffered_response_index": self.buffered_response_index,
        }


class BufferedRecovery(ProviderRecovery):
    """Deliver one already-received response without another dispatch or trace event."""

    def __init__(self, original: ProviderRecovery, index: int, model: str) -> None:
        super().__init__(original.policy, original.client, original.trace, original.persist)
        event = Exchange.model_validate(self.trace[index])
        if (
            index != len(self.trace) - 1
            or event.status_code != 200
            or event.response is None
            or event.recovery is not None
            or event.response.get("model") != model
            or event.response.get("error") is not None
            or event.response.get("status") not in ("completed", "incomplete", "refusal")
        ):
            raise ValueError("Saved late response is not a complete eligible provider exchange")
        self.buffered_index: int | None = index

    def post(
        self,
        endpoint: str,
        headers: dict[str, str],
        payload: dict[str, JsonValue],
        pin: tuple[str, ...],
        timeout: float,
    ) -> RecoveredResponse:
        if self.buffered_index is None:
            return super().post(endpoint, headers, payload, pin, timeout)
        event = Exchange.model_validate(self.trace[self.buffered_index])
        if event.request != payload or event.response is None:
            raise ProviderBlocked("Saved response differs from the exact pending request")
        if self.cancelled.is_set():
            raise ProviderBlocked("provider recovery cancelled")
        self.buffered_index = None
        return RecoveredResponse(event.response, 0, 0)


class WorkspaceResumeSession(ProviderSession):
    """Use the frozen Responses turn implementation with an explicitly captured resume shim."""

    def __init__(
        self,
        config: ModelConfig,
        api_key: str,
        client: httpx.Client,
        resume: ProviderResumeState,
        trace_path: Path | None = None,
        rejected_call_ids: tuple[str, ...] = (),
        *,
        max_reported_tokens: int,
        buffered_response_index: int | None = None,
    ) -> None:
        if config.provider != "responses" or config.recovery is None or config.openrouter is None:
            raise ValueError("Workspace restoration requires the frozen OpenRouter instrument")
        super().__init__(config, api_key, client, Purpose.IMPLEMENT, trace_path, resume)
        self._purpose = Purpose.EDIT_WORKSPACE
        self._rejected_calls.update(rejected_call_ids)
        self._max_reported_tokens = max_reported_tokens
        self._buffered_recovery: BufferedRecovery | None = None
        if buffered_response_index is not None:
            assert self._recovery is not None
            self._buffered_recovery = BufferedRecovery(
                self._recovery, buffered_response_index, config.model
            )
            self._recovery = self._buffered_recovery

    def turn(
        self, prompt: str, results: tuple[ToolResult, ...], max_output: int | None, timeout: float
    ) -> Turn:
        known, _ = wire_usage(self.trace)
        remaining = self._max_reported_tokens - known
        pending_cap = (
            self._ready_request.get("max_output_tokens")
            if self._ready_request is not None
            else None
        )
        buffered = (
            self._buffered_recovery is not None
            and self._buffered_recovery.buffered_index is not None
        )
        if not buffered and (
            remaining <= 0
            or (
                self._ready_request is not None
                and (not isinstance(pending_cap, int) or pending_cap > remaining)
            )
        ):
            raise ProviderDeadline("known wire token budget exhausted before dispatch", 0)
        if max_output is None:
            raise ValueError("Workspace continuation requires an explicit output cap")
        turn = super().turn(
            prompt, results, max_output if buffered else min(max_output, remaining), timeout
        )
        known, _ = wire_usage(self.trace)
        return turn.model_copy(update={"cumulative_tokens": known})


class Exchange(BaseModel):
    request: dict[str, JsonValue]
    status_code: int | None = None
    response: dict[str, JsonValue] | None = None
    recovery: dict[str, JsonValue] | None = None


class CapturedDispatch(Exception):
    pass


def wire_usage(trace: Sequence[JsonValue]) -> tuple[int, int]:
    known = unavailable = 0
    for exchange in TypeAdapter(tuple[Exchange, ...]).validate_python(trace):
        usage = exchange.response.get("usage") if exchange.response is not None else None
        if usage is None:
            unavailable += 1
        else:
            reported = WireUsage.model_validate(usage)
            known += reported.input_tokens + reported.output_tokens
    return known, unavailable


def _digest(value: JsonValue) -> str:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    ).hexdigest()


def load_workspace_restoration(
    binding: CheckpointBinding, catalog: Catalog, manifest: FileBinding
) -> WorkspaceRestoration:
    """Read only: verify the accepted prefix using a local MockTransport and public file replay."""
    approval = CheckpointManifest.model_validate_json(manifest.read())
    adapter_sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    if binding not in approval.checkpoints or approval.adapter_sha256 != adapter_sha:
        raise ValueError("Checkpoint or operational adapter differs from the sealed manifest")
    raw_plan = binding.plan.read_bytes()
    if hashlib.sha256(raw_plan).hexdigest() != binding.plan_sha256:
        raise ValueError("Frozen parent plan hash changed")
    plan = Plan.model_validate_json(raw_plan)
    validate_plan(plan, catalog)
    attempt = next(a for a in plan.attempts if a.id == binding.attempt_id)
    config, budget = plan.config.models[attempt.model], plan.config.budget
    if (
        plan.config.interaction != "workspace-edit"
        or config.provider != "responses"
        or config.recovery is None
        or config.openrouter is None
        or plan.harness_digest != approval.base_harness_digest
        or not isinstance(budget.max_output_tokens, int)
    ):
        raise ValueError("Checkpoint is outside the frozen workspace-edit instrument")
    files = {}
    for item in binding.files:
        path = binding.parent_directory / item.path
        if path.is_symlink() or not path.is_file():
            raise ValueError("Checkpoint evidence must be regular files")
        raw = path.read_bytes()
        if len(raw) != item.bytes or hashlib.sha256(raw).hexdigest() != item.sha256:
            raise ValueError("Checkpoint evidence hash or bytes changed")
        files[item.path] = raw
    actual = {
        str(p.relative_to(binding.parent_directory))
        for p in binding.parent_directory.rglob("*")
        if p.is_file()
    }
    if len(files) != len(binding.files) or files.keys() != actual or "result.json" in files:
        raise ValueError("Checkpoint inventory is incomplete or already terminal")
    pending = PendingAttempt.model_validate_json(files["pending-state.json"])
    if (pending.attempt, pending.image, pending.catalog_digest, pending.harness_digest) != (
        attempt,
        plan.image,
        plan.catalog_digest,
        plan.harness_digest,
    ):
        raise ValueError("Checkpoint differs from its original frozen coordinate")
    turns = TypeAdapter(tuple[Turn, ...]).validate_json(files["turns.json"])
    tools = TypeAdapter(tuple[SavedTool, ...]).validate_json(files.get("tools.json", b"[]"))
    trace = TypeAdapter(tuple[JsonValue, ...]).validate_json(files["provider.json"])
    events = TypeAdapter(tuple[Exchange, ...]).validate_python(trace)
    wire_known, wire_unavailable = wire_usage(trace)
    if len(turns) >= budget.max_turns or pending.implementation_seconds >= budget.max_seconds:
        raise ValueError("Checkpoint has no remaining editing budget")
    if plan.config.completion == "model-stop" and pending.compilation_checks:
        raise ValueError("Raw checkpoint contains compiler feedback")
    known = max(
        sum(t.usage.total for t in turns if t.usage is not None),
        max((t.cumulative_tokens or 0 for t in turns), default=0),
    )
    if known >= budget.max_reported_tokens:
        raise ValueError("Checkpoint has no remaining token budget")
    initial = files["prompt.txt"].decode()
    if initial != "Implement the change in TASK.md. The complete public module is in /work.":
        raise ValueError("Checkpoint initial prompt differs")
    checks = {check.after_turn: check for check in pending.compilation_checks}
    if len(checks) != len(pending.compilation_checks):
        raise ValueError("Duplicate compiler checks")
    if (
        checks
        and TypeAdapter(tuple[CompilationCheck, ...]).validate_json(
            files["compilation-checks.json"]
        )
        != pending.compilation_checks
    ):
        raise ValueError("Compiler transcript differs")
    cursor = tool_cursor = 0
    prompt = initial
    results: tuple[ToolResult, ...] = ()
    captured: dict[str, JsonValue] | None = None
    selected: Exchange | None = None

    def transport(request: httpx.Request) -> httpx.Response:
        nonlocal captured
        captured = TypeAdapter(dict[str, JsonValue]).validate_json(request.content)
        if selected is None:
            raise CapturedDispatch()
        return httpx.Response(200, json=selected.response)

    variant = catalog.variant(attempt.variant)
    public_files: list[RestoredFile] = []
    compilation_files: list[RestoredFile] = []
    with (
        TemporaryDirectory(prefix="langbench-checkpoint-audit-") as temporary,
        httpx.Client(transport=httpx.MockTransport(transport)) as client,
    ):
        workspace = Path(temporary) / "work"
        catalog.materialize(variant, workspace)
        editor = WorkspaceEditor(workspace, variant.source, budget.runtime_output_bytes)
        session = ProviderSession(config, "", client, Purpose.EDIT_WORKSPACE)
        for index, expected in enumerate(turns, 1):
            if expected.termination not in ("complete", "tool_use"):
                raise ValueError("Terminal model response cannot belong to a paused prefix")
            start = cursor
            while cursor < len(events) and events[cursor].recovery is not None:
                cursor += 1
            if (
                cursor == len(events)
                or events[cursor].status_code != 200
                or events[cursor].response is None
            ):
                raise ValueError("Accepted turn lacks its completed raw response")
            selected = events[cursor]
            cap = min(
                budget.max_output_tokens,
                budget.max_reported_tokens
                - max(
                    sum(t.usage.total for t in turns[: index - 1] if t.usage is not None),
                    max((t.cumulative_tokens or 0 for t in turns[: index - 1]), default=0),
                ),
            )
            decoded = session.turn(prompt, results, cap, budget.max_seconds)
            if (
                any(event.request != captured for event in events[start : cursor + 1])
                or decoded.model_copy(
                    update={"infrastructure_seconds": expected.infrastructure_seconds}
                )
                != expected
            ):
                raise ValueError("Accepted request, normalized response or usage differs")
            cursor += 1
            prompt, outputs = "", []
            for call in expected.calls:
                if tool_cursor >= len(tools):
                    raise ValueError("Accepted call lacks saved tool feedback")
                saved = tools[tool_cursor]
                output = (
                    call.error
                    if call.error is not None
                    else editor.perform(call.name, call.command)
                )
                if (saved.id, saved.command, saved.output) != (call.id, call.command, output):
                    raise ValueError("Saved file operation or output differs")
                outputs.append(ToolResult(id=call.id, output=output))
                tool_cursor += 1
            results = tuple(outputs)
            check = checks.get(index)
            if check is not None:
                source = (workspace / variant.source).read_bytes()
                folder = f"compilation/{len(compilation_files) // 2 + 1}/"
                if (
                    expected.calls
                    or hashlib.sha256(source).hexdigest() != check.source_sha256
                    or files[folder + "source.txt"] != source
                    or CommandResult.model_validate_json(files[folder + "build.json"])
                    != check.build
                ):
                    raise ValueError("Compiler check source/build binding differs")
                if check.build.status == "exited" and check.build.exit_code == 0:
                    raise ValueError("Passing completed check cannot be a paused prefix")
                prompt = json.dumps(
                    {
                        "compilation_feedback": {
                            "build": check.build.model_dump(mode="json"),
                            "source_sha256": check.source_sha256,
                        },
                        "instruction": (
                            "Completion is blocked: this revision did not pass its compiler or "
                            "syntax check. Fix the source and submit again. "
                            "This checks buildability "
                            "only; no behavioral tests or correctness verdict were supplied."
                        ),
                    }
                )
                if prompt != check.feedback:
                    raise ValueError("Compiler feedback differs from the frozen runner")
                results = ()
                compilation_files.extend(
                    RestoredFile(path=folder + name, contents=files[folder + name])
                    for name in ("source.txt", "build.json")
                )
            elif not expected.calls:
                raise ValueError("A completed raw or checked submission cannot be a paused prefix")
        if (
            tool_cursor != len(tools)
            or pending.next_prompt != prompt
            or pending.tool_results != results
            or any(index < 1 or index > len(turns) for index in checks)
        ):
            raise ValueError("Checkpoint pending feedback or tool population differs")
        selected = None
        try:
            session.turn(
                prompt,
                results,
                min(budget.max_output_tokens, budget.max_reported_tokens - known),
                budget.max_seconds,
            )
        except CapturedDispatch:
            pass
        if captured is None or any(event.request != captured for event in events[cursor:]):
            raise ValueError("Pending dispatch differs from the exact saved request")
        ready_request = captured
        rejected = tuple(sorted(session._rejected_calls))
        candidates = [i for i in range(cursor, len(events)) if events[i].response is not None]
        buffered_index: int | None = None
        if candidates:
            if len(candidates) != 1 or candidates[0] != len(events) - 1:
                raise ValueError("Checkpoint has ambiguous unaccepted responses")
            buffered_index = candidates[0]
            selected = events[buffered_index]
            if (
                selected.status_code != 200
                or selected.recovery is not None
                or selected.response is None
                or selected.response.get("model") != config.model
                or selected.response.get("error") is not None
            ):
                raise ValueError("Saved late response is outside the configured served model")
            decoded = session.turn(
                "",
                (),
                min(budget.max_output_tokens, budget.max_reported_tokens - known),
                budget.max_seconds,
            )
            if captured != ready_request or decoded.termination not in (
                "complete",
                "tool_use",
                "truncated",
                "refused",
            ):
                raise ValueError("Saved late response cannot be safely normalized")
        pending_cap = captured.get("max_output_tokens")
        if (
            not isinstance(pending_cap, int)
            or buffered_index is None
            and wire_known + pending_cap > budget.max_reported_tokens
        ):
            raise ValueError(
                "Known wire usage leaves insufficient budget for exact pending dispatch"
            )
        required = {"prompt.txt", "turns.json", "provider.json", "pending-state.json"}
        if "tools.json" in files:
            required.add("tools.json")
        if checks:
            required.add("compilation-checks.json")
            required.update(file.path for file in compilation_files)
        expected_public = {
            str(p.relative_to(workspace)) for p in workspace.rglob("*") if p.is_file()
        }
        expected_public.add("public-tests.json")
        if pending.public_files.keys() != expected_public:
            raise ValueError("Checkpoint public file population differs from the frozen workspace")
        for name, metadata in pending.public_files.items():
            RestorationFile.relative_file(name)
            path = workspace / name
            if metadata.state == "saved":
                captured_name = "pending-workspace/" + name
                raw = files[captured_name]
                if (
                    hashlib.sha256(raw).hexdigest() != metadata.detail
                    or not path.is_file()
                    or path.read_bytes() != raw
                ):
                    raise ValueError("Captured public file differs from accepted file operations")
                required.add(captured_name)
                public_files.append(RestoredFile(path=name, contents=raw))
            elif metadata.state != "unavailable" or name != "public-tests.json" or path.exists():
                raise ValueError("Unsupported unavailable or symlink public capture")
        if files.keys() != required:
            raise ValueError("Approved checkpoint inventory has unbound files")
    return WorkspaceRestoration(
        parent_plan_sha256=binding.plan_sha256,
        parent_harness_digest=plan.harness_digest,
        parent_attempt=attempt,
        parent_started_at=pending.started_at,
        child_attempt=attempt,
        child_plan_digest=_digest(plan.model_dump(mode="json")),
        provider=ProviderResumeState(request=ready_request, trace=trace),
        turns=turns,
        tools=tools,
        compilation_checks=pending.compilation_checks,
        public_files=tuple(public_files),
        compilation_files=tuple(compilation_files),
        implementation_seconds=pending.implementation_seconds,
        infrastructure_seconds=pending.infrastructure_seconds,
        evidence=binding.files,
        request_sha256=_digest(ready_request),
        trace_prefix_sha256=_digest(list(trace)),
        retired_response_indices=tuple(
            i
            for i in range(cursor, len(events))
            if events[i].response is not None and i != buffered_index
        ),
        parent_checkpoint_path=binding.parent_directory,
        checkpoint_manifest=manifest,
        operational_adapter_sha256=adapter_sha,
        rejected_call_ids=rejected,
        wire_known_tokens=wire_known,
        wire_unavailable_usage_requests=wire_unavailable,
        buffered_response_index=buffered_index,
    )
