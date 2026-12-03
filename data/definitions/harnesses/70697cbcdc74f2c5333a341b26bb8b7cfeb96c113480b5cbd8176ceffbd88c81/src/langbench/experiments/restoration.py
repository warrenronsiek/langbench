# @feature experiments
# @feature execution
# @spec docs/features/experiments.md
# @spec docs/features/execution.md
# @entrypoint load_restoration
# @boundary Approved checkpoint files/provider JSON retain historical bytes, not process state.
"""Restore an approved unfinished logical prefix into a newly frozen execution attempt."""

import hashlib
import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field, JsonValue, TypeAdapter, field_validator

from langbench.catalog.models import Record
from langbench.execution.sandbox import CommandResult
from langbench.experiments.plan import Attempt, Plan
from langbench.providers.api import (
    OPENROUTER_SHELL_SCHEMA,
    SYSTEM_PROMPT,
    TOOL_DESCRIPTION,
    Block,
    Envelope,
    ProviderResumeState,
    ShellInput,
    ToolCall,
    ToolResult,
    Turn,
    Usage,
    WireUsage,
)


class CompilationCheck(Record):
    after_turn: int = Field(ge=1)
    source_sha256: str
    build: CommandResult
    feedback: str | None = None


class PendingPublicFile(Record):
    state: Literal["saved", "symlink", "unavailable"]
    detail: str


class PendingAttempt(Record):
    state: Literal["provider-blocked"] = "provider-blocked"
    attempt: Attempt
    started_at: str
    image: str
    catalog_digest: str
    harness_digest: str
    reason: str
    next_prompt: str
    tool_results: tuple[ToolResult, ...]
    implementation_seconds: float = Field(ge=0)
    infrastructure_seconds: float = Field(ge=0)
    compilation_checks: tuple[CompilationCheck, ...]
    public_files: dict[str, PendingPublicFile]


class RestorationFile(Record):
    path: str
    sha256: str = Field(pattern="^[a-f0-9]{64}$")
    bytes: int = Field(ge=0)

    @field_validator("path")
    @classmethod
    def relative_file(cls, value: str) -> str:
        path = Path(value)
        if (
            path.is_absolute()
            or not path.parts
            or path.as_posix() != value
            or any(p in (".", "..") for p in path.parts)
        ):
            raise ValueError("restoration files require safe relative paths")
        return value


class SavedTool(Record):
    id: str
    command: str
    output: str


class RestoredFile(Record):
    path: str
    contents: bytes


class AttemptRestoration(Record):
    parent_plan_sha256: str
    parent_harness_digest: str
    parent_attempt: Attempt
    parent_started_at: str
    child_attempt: Attempt
    child_plan_digest: str
    provider: ProviderResumeState
    turns: tuple[Turn, ...]
    tools: tuple[SavedTool, ...]
    compilation_checks: tuple[CompilationCheck, ...]
    public_files: tuple[RestoredFile, ...]
    compilation_files: tuple[RestoredFile, ...]
    implementation_seconds: float = Field(ge=0)
    infrastructure_seconds: float = Field(ge=0)
    evidence: tuple[RestorationFile, ...]
    request_sha256: str
    trace_prefix_sha256: str
    retired_response_indices: tuple[int, ...]

    def validate_child(self, plan: Plan, attempt: Attempt) -> None:
        if self.child_attempt != attempt or self.child_plan_digest != _digest(
            plan.model_dump(mode="json")
        ):
            raise ValueError("restoration belongs to a different child plan or attempt")

    def restore_files(self, workspace: Path, destination: Path) -> None:
        for file in self.public_files:
            target = workspace / file.path
            if target.is_symlink() or not target.is_file():
                raise ValueError("restored public file is absent from materialized fixture")
            target.write_bytes(file.contents)
        for file in self.compilation_files:
            target = destination / file.path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(file.contents)

    def receipt(self, plan: Plan, started_at: str) -> dict[str, JsonValue]:
        return {
            "schema_version": 1,
            "parent_attempt_id": self.parent_attempt.id,
            "parent_plan_sha256": self.parent_plan_sha256,
            "parent_harness_digest": self.parent_harness_digest,
            "parent_started_at": self.parent_started_at,
            "child_attempt_id": self.child_attempt.id,
            "child_plan_digest": self.child_plan_digest,
            "child_harness_digest": plan.harness_digest,
            "resumed_at": started_at,
            "prefix_turns": len(self.turns),
            "prefix_tools": len(self.tools),
            "prefix_requests": len(self.provider.trace),
            "prefix_compiler_checks": len(self.compilation_checks),
            "prefix_known_tokens": max(
                sum(turn.usage.total for turn in self.turns if turn.usage is not None),
                max((turn.cumulative_tokens or 0 for turn in self.turns), default=0),
            ),
            "implementation_seconds_consumed": self.implementation_seconds,
            "infrastructure_seconds_consumed": self.infrastructure_seconds,
            "request_sha256": self.request_sha256,
            "trace_prefix_sha256": self.trace_prefix_sha256,
            "retired_response_indices": list(self.retired_response_indices),
            "evidence": [file.model_dump(mode="json") for file in self.evidence],
            "public_file_hashes": {
                file.path: hashlib.sha256(file.contents).hexdigest() for file in self.public_files
            },
            "budget": plan.config.budget.model_dump(mode="json"),
            "physical_process_snapshot": False,
        }


class _TraceEvent(BaseModel):
    request: dict[str, JsonValue]
    response: Envelope | None = None
    recovery: dict[str, JsonValue] | None = None


def _digest(value: JsonValue) -> str:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    ).hexdigest()


def load_restoration(
    parent_plan_path: Path,
    parent_directory: Path,
    child_plan: Plan,
    child_attempt: Attempt,
    parent_plan_sha256: str,
    approved_files: tuple[RestorationFile, ...],
) -> AttemptRestoration:
    """Verify one approved checkpoint and reconstruct its exact ready-to-dispatch request."""
    if hashlib.sha256(parent_plan_path.read_bytes()).hexdigest() != parent_plan_sha256:
        raise ValueError("parent plan hash differs from restoration approval")
    if (parent_directory / "result.json").exists():
        raise ValueError("a terminal parent result cannot be restored")
    files: dict[str, bytes] = {}
    for item in approved_files:
        path = parent_directory / item.path
        if path.is_symlink() or not path.is_file():
            raise ValueError("approved restoration evidence must be regular files")
        contents = path.read_bytes()
        if len(contents) != item.bytes or hashlib.sha256(contents).hexdigest() != item.sha256:
            raise ValueError("approved restoration file hash or bytes changed")
        files[item.path] = contents
    if len(files) != len(approved_files):
        raise ValueError("duplicate approved restoration evidence")
    parent = Plan.model_validate_json(parent_plan_path.read_bytes())
    pending = PendingAttempt.model_validate_json(files["pending-state.json"])
    before, after = pending.attempt, child_attempt
    if (
        before not in parent.attempts
        or after not in child_plan.attempts
        or before.id == after.id
        or (before.variant, before.model, before.repetition, before.domain)
        != (after.variant, after.model, after.repetition, after.domain)
        or pending.image != parent.image
        or pending.catalog_digest != parent.catalog_digest
        or pending.harness_digest != parent.harness_digest
        or parent.image != child_plan.image
        or parent.catalog_digest != child_plan.catalog_digest
        or parent.config.budget != child_plan.config.budget
        or parent.config.models != child_plan.config.models
        or parent.config.interaction != child_plan.config.interaction
        or parent.config.completion != child_plan.config.completion
        or child_plan.config.interaction != "agentic-shell"
        or child_plan.config.completion != "compile-gated"
    ):
        raise ValueError("parent checkpoint and child execution definitions differ")
    turns = TypeAdapter(tuple[Turn, ...]).validate_json(files["turns.json"])
    tools = TypeAdapter(tuple[SavedTool, ...]).validate_json(files.get("tools.json", b"[]"))
    trace = TypeAdapter(tuple[JsonValue, ...]).validate_json(files["provider.json"])
    events = TypeAdapter(tuple[_TraceEvent, ...]).validate_python(trace)
    if not turns or not events or len(turns) > child_plan.config.budget.max_turns:
        raise ValueError("restoration requires a bounded accepted prefix")
    context: list[JsonValue] = [{"role": "user", "content": files["prompt.txt"].decode()}]
    accepted = cursor = known = 0
    retired: list[int] = []
    checks = {check.after_turn: check for check in pending.compilation_checks}
    config, budget = parent.config.models[before.model], parent.config.budget
    if config.openrouter is None or config.recovery is None:
        raise ValueError("restoration requires the declared OpenRouter recovery instrument")
    routing = config.openrouter

    def request() -> dict[str, JsonValue]:
        if not isinstance(budget.max_output_tokens, int):
            raise ValueError("restoration requires an explicit API output cap")
        result: dict[str, JsonValue] = {
            "model": config.model,
            "instructions": SYSTEM_PROMPT,
            "input": list(context),
            "store": False,
            "max_output_tokens": min(budget.max_output_tokens, budget.max_reported_tokens - known),
            "tools": [
                {
                    "type": "function",
                    "name": "shell",
                    "strict": True,
                    "description": TOOL_DESCRIPTION,
                    "parameters": OPENROUTER_SHELL_SCHEMA,
                }
            ],
            "provider": routing.model_dump(mode="json"),
        }
        if config.reasoning_effort is not None:
            result["reasoning"] = {"effort": config.reasoning_effort}
        return result

    for index, event in enumerate(events):
        if event.request != request():
            raise ValueError("checkpoint provider context or request settings differ")
        response = event.response
        if event.recovery is not None:
            continue
        if accepted == len(turns):
            if response is not None:
                retired.append(index)
            continue
        turn = turns[accepted]
        if response is None or response.status != "completed" or response.model != turn.model:
            raise ValueError("accepted checkpoint response cannot be reconstructed")
        usage = None
        if response.usage is not None:
            wire = WireUsage.model_validate(response.usage)
            usage = Usage(
                input=wire.input_tokens,
                output=wire.output_tokens,
                cached_input=wire.input_tokens_details.get("cached_tokens"),
                cache_write_input=wire.input_tokens_details.get("cache_write_tokens", 0),
                reasoning_output=wire.output_tokens_details.get("reasoning_tokens"),
            )
        if turn.usage != usage:
            raise ValueError("checkpoint normalized usage differs from raw accepted usage")
        calls: list[ToolCall] = []
        for response_item in response.output:
            block = Block.model_validate(response_item)
            if block.type == "function_call":
                arguments = ShellInput.model_validate_json(block.arguments)
                calls.append(ToolCall(id=block.call_id, name=block.name, **arguments.model_dump()))
        if tuple(calls) != turn.calls:
            raise ValueError("accepted checkpoint calls differ from raw response")
        context.extend(response.output)
        last_feedback: list[ToolResult] = []
        for call in calls:
            if cursor >= len(tools):
                raise ValueError("accepted checkpoint call lacks saved execution")
            tool = tools[cursor]
            if call.error or (tool.id, tool.command) != (call.id, call.command):
                raise ValueError("saved tool execution differs from accepted call")
            context.append(
                {"type": "function_call_output", "call_id": tool.id, "output": tool.output}
            )
            last_feedback.append(ToolResult(id=tool.id, output=tool.output))
            cursor += 1
        accepted += 1
        check = checks.get(accepted)
        next_prompt = check.feedback if check is not None else None
        if next_prompt:
            context.append({"role": "user", "content": next_prompt})
        if accepted == len(turns) and (
            tuple(last_feedback) != pending.tool_results
            or (next_prompt or "") != pending.next_prompt
        ):
            raise ValueError("checkpoint pending feedback differs from the accepted prefix")
        known = max(
            sum(t.usage.total for t in turns[:accepted] if t.usage is not None),
            max((t.cumulative_tokens or 0 for t in turns[:accepted]), default=0),
        )
    if accepted != len(turns) or cursor != len(tools):
        raise ValueError("checkpoint turn/tool populations differ")
    required = {"pending-state.json", "provider.json", "turns.json", "prompt.txt"}
    if (parent_directory / "tools.json").exists():
        required.add("tools.json")
    public: list[RestoredFile] = []
    for name, metadata in pending.public_files.items():
        RestorationFile.relative_file(name)
        capture = "pending-workspace/" + name
        if metadata.state == "saved":
            required.add(capture)
            contents = files[capture]
            if hashlib.sha256(contents).hexdigest() != metadata.detail:
                raise ValueError("public checkpoint hash differs from captured metadata")
            public.append(RestoredFile(path=name, contents=contents))
        elif metadata.state != "unavailable" or name != "public-tests.json":
            raise ValueError("checkpoint has an unsupported unavailable or symlink public file")
    compilation_files: list[RestoredFile] = []
    if pending.compilation_checks:
        required.add("compilation-checks.json")
        if (
            TypeAdapter(tuple[CompilationCheck, ...]).validate_json(
                files["compilation-checks.json"]
            )
            != pending.compilation_checks
        ):
            raise ValueError("checkpoint compiler checks differ")
        for name, contents in files.items():
            if name.startswith("compilation/"):
                required.add(name)
                compilation_files.append(RestoredFile(path=name, contents=contents))
    if required != files.keys():
        raise ValueError("approved restoration inventory differs from the checkpoint")
    return AttemptRestoration(
        parent_plan_sha256=parent_plan_sha256,
        parent_harness_digest=parent.harness_digest,
        parent_attempt=before,
        parent_started_at=pending.started_at,
        child_attempt=after,
        child_plan_digest=_digest(child_plan.model_dump(mode="json")),
        provider=ProviderResumeState(request=request(), trace=trace),
        turns=turns,
        tools=tools,
        compilation_checks=pending.compilation_checks,
        public_files=tuple(public),
        compilation_files=tuple(compilation_files),
        implementation_seconds=pending.implementation_seconds,
        infrastructure_seconds=pending.infrastructure_seconds,
        evidence=approved_files,
        request_sha256=_digest(request()),
        trace_prefix_sha256=_digest(list(trace)),
        retired_response_indices=tuple(retired),
    )
