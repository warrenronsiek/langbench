# @feature experiments
# @spec docs/features/experiments.md
# @entrypoint run_attempt
# @boundary Attempt artifacts contain model text and raw replay transcripts.
import hashlib
import json
import time
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Literal

import httpx
from pydantic import Field, ValidationError

from langbench.catalog.models import Record
from langbench.catalog.store import Catalog
from langbench.execution.edits import apply_source_edits, read_editable_source
from langbench.execution.grading import Grade, compile_submission, grade, read_submission
from langbench.execution.sandbox import DockerSandbox
from langbench.execution.submission import (
    public_feedback,
    source_edits_feedback,
    source_edits_packet,
    source_packet,
)
from langbench.execution.workspace import WorkspaceEditor
from langbench.experiments.plan import Attempt, Plan, validate_plan
from langbench.experiments.restoration import AttemptRestoration
from langbench.experiments.restoration import CompilationCheck as CompilationCheck
from langbench.experiments.restoration import PendingAttempt as PendingAttempt
from langbench.experiments.restoration import PendingPublicFile as PendingPublicFile
from langbench.providers.api import (
    ProviderBlocked,
    ProviderError,
    Purpose,
    SourceEditsSubmission,
    SourceSubmission,
    ToolResult,
    Turn,
)
from langbench.providers.recovery import ProviderDeadline
from langbench.providers.session import SessionGroup, create_session

AttemptStatus = Literal[
    "completed",
    "budget_exhausted",
    "refused",
    "truncated",
    "submission_error",
    "provider_error",
    "infrastructure_error",
]


class AttemptResult(Record):
    schema_version: int = 1
    attempt: Attempt
    started_at: str
    image: str
    catalog_digest: str
    harness_digest: str
    prompt_digest: str
    source_digest: str | None
    status: AttemptStatus
    error: str | None
    turns: tuple[Turn, ...]
    tool_calls: int
    implementation_seconds: float
    grade: Grade | None
    total_tokens: int | None
    cost_usd: Decimal | None
    known_tokens: int | None = Field(default=None, ge=0)
    known_cost_usd: Decimal | None = Field(default=None, ge=0)
    compilation_checks: tuple[CompilationCheck, ...] = ()
    infrastructure_seconds: float = Field(default=0, ge=0)


def _reported_tokens(turns: list[Turn]) -> int:
    return max(
        sum(turn.usage.total for turn in turns if turn.usage is not None),
        max((turn.cumulative_tokens or 0 for turn in turns), default=0),
    )


def run_attempt(
    plan: Plan,
    attempt: Attempt,
    catalog: Catalog,
    destination: Path,
    api_key: str,
    client: httpx.Client,
    session_group: SessionGroup | None = None,
    restoration: AttemptRestoration | None = None,
) -> AttemptResult:
    validate_plan(plan, catalog)
    if attempt not in plan.attempts:
        raise ValueError("attempt is not in the frozen plan")
    if restoration is not None:
        restoration.validate_child(plan, attempt)
    destination.mkdir(parents=True, exist_ok=False)
    config = plan.config.models[attempt.model]
    budget = plan.config.budget
    variant = catalog.variant(attempt.variant)
    purpose = {
        "agentic-shell": Purpose.IMPLEMENT,
        "workspace-edit": Purpose.EDIT_WORKSPACE,
        "source-revision": Purpose.SUBMIT_SOURCE,
        "source-edits": Purpose.SUBMIT_EDITS,
    }[plan.config.interaction]
    read_source = (
        read_editable_source
        if purpose in (Purpose.SUBMIT_EDITS, Purpose.EDIT_WORKSPACE)
        else read_submission
    )
    session = (
        create_session(
            config,
            api_key,
            client,
            purpose,
            trace_path=destination / "provider.json",
            resume=restoration.provider,
        )
        if restoration is not None
        else (
            create_session(
                config, api_key, client, purpose, trace_path=destination / "provider.json"
            )
            if config.recovery is not None or config.provider == "claude-cli"
            else create_session(config, api_key, client, purpose)
        )
    )
    if session_group is not None:
        session_group.add(session)
    started_at = datetime.now(UTC).isoformat()
    infrastructure_seconds = restoration.infrastructure_seconds if restoration is not None else 0.0
    consumed_active = restoration.implementation_seconds if restoration is not None else 0.0
    started = time.monotonic() - consumed_active - infrastructure_seconds
    turns = list(restoration.turns) if restoration is not None else []
    tools = [tool.model_dump() for tool in restoration.tools] if restoration is not None else []
    compilation_checks = list(restoration.compilation_checks) if restoration is not None else []
    source_digest = None
    status: AttemptStatus = "budget_exhausted"
    error = None
    evaluation = None
    prompt = "Implement the change in TASK.md. The complete public module is in /work."
    prompt_digest = hashlib.sha256(prompt.encode()).hexdigest()
    implementation_seconds = 0.0
    source_ready = False
    try:
        sandbox = DockerSandbox(plan.image, output_limit=budget.runtime_output_bytes)
        with TemporaryDirectory(prefix="langbench-solver-") as temporary:
            workspace = Path(temporary) / "work"
            catalog.materialize(variant, workspace)
            editor = (
                WorkspaceEditor(workspace, variant.source, budget.runtime_output_bytes)
                if purpose == Purpose.EDIT_WORKSPACE
                else None
            )
            if restoration is not None:
                restoration.restore_files(workspace, destination)
                (destination / "restoration.json").write_text(
                    json.dumps(restoration.receipt(plan, started_at), indent=2) + "\n"
                )
                (destination / "tools.json").write_text(json.dumps(tools, indent=2) + "\n")
                (destination / "turns.json").write_text(
                    "[" + ",".join(turn.model_dump_json() for turn in turns) + "]\n"
                )
                if compilation_checks:
                    (destination / "compilation-checks.json").write_text(
                        "[" + ",".join(c.model_dump_json() for c in compilation_checks) + "]\n"
                    )
            if purpose.is_source_submission:
                packet = source_edits_packet if purpose == Purpose.SUBMIT_EDITS else source_packet
                prompt = packet(catalog, variant, workspace)
                prompt_digest = hashlib.sha256(prompt.encode()).hexdigest()
            (destination / "prompt.txt").write_text(prompt)
            if restoration is not None:
                prompt = ""
            results: tuple[ToolResult, ...] = ()
            for round_index in range(len(turns), budget.max_turns):
                remaining = budget.max_seconds - (
                    time.monotonic() - started - infrastructure_seconds
                )
                known_tokens = _reported_tokens(turns)
                if remaining <= 0 or known_tokens >= budget.max_reported_tokens:
                    break
                revision = None
                if purpose.is_source_submission:
                    revision = destination / "revisions" / str(round_index + 1)
                    revision.mkdir(parents=True)
                    (revision / "prompt.txt").write_text(prompt)
                try:
                    turn = session.turn(
                        prompt,
                        results,
                        None
                        if budget.max_output_tokens == "provider-default"
                        else min(
                            budget.max_output_tokens, budget.max_reported_tokens - known_tokens
                        ),
                        remaining,
                    )
                except ProviderDeadline as failure:
                    infrastructure_seconds += failure.infrastructure_seconds
                    break
                except ProviderBlocked as failure:
                    infrastructure_seconds += failure.infrastructure_seconds
                    saved = destination / "pending-workspace"
                    saved.mkdir()
                    starter = catalog.directory(variant) / "starter"
                    names = {
                        str(path.relative_to(starter))
                        for path in starter.rglob("*")
                        if path.is_file()
                    }
                    names.update(("TASK.md", "public-tests.json"))
                    public_files: dict[str, PendingPublicFile] = {}
                    for name in sorted(names):
                        path = workspace / name
                        try:
                            if path.is_symlink():
                                public_files[name] = PendingPublicFile(
                                    state="symlink", detail=str(path.readlink())
                                )
                            elif path.is_file() and path.stat().st_size <= 262144:
                                contents = path.read_bytes()
                                target = saved / name
                                target.parent.mkdir(parents=True, exist_ok=True)
                                target.write_bytes(contents)
                                public_files[name] = PendingPublicFile(
                                    state="saved", detail=hashlib.sha256(contents).hexdigest()
                                )
                            else:
                                public_files[name] = PendingPublicFile(
                                    state="unavailable",
                                    detail="Missing, nonregular or above the 256 KiB capture limit",
                                )
                        except OSError as capture_failure:
                            public_files[name] = PendingPublicFile(
                                state="unavailable", detail=type(capture_failure).__name__
                            )
                    (destination / "provider.json").write_text(json.dumps(session.trace, indent=2))
                    (destination / "turns.json").write_text(
                        "[" + ",".join(item.model_dump_json() for item in turns) + "]\n"
                    )
                    (destination / "pending-state.json").write_text(
                        PendingAttempt(
                            attempt=attempt,
                            started_at=started_at,
                            image=plan.image,
                            catalog_digest=plan.catalog_digest,
                            harness_digest=plan.harness_digest,
                            reason=str(failure),
                            next_prompt=prompt,
                            tool_results=results,
                            implementation_seconds=max(
                                0, time.monotonic() - started - infrastructure_seconds
                            ),
                            infrastructure_seconds=infrastructure_seconds,
                            compilation_checks=tuple(compilation_checks),
                            public_files=public_files,
                        ).model_dump_json(indent=2)
                        + "\n"
                    )
                    raise
                infrastructure_seconds += turn.infrastructure_seconds
                turns.append(turn)
                # Persist each provider turn before executing any model command.
                (destination / "provider.json").write_text(json.dumps(session.trace, indent=2))
                (destination / "turns.json").write_text(
                    "[" + ",".join(item.model_dump_json() for item in turns) + "]\n"
                )
                if purpose == Purpose.SUBMIT_EDITS:
                    assert revision is not None
                    (revision / "edits.json").write_bytes(turn.text.encode("utf-8"))
                prompt = ""
                if turn.termination in ("refused", "truncated", "provider_error"):
                    status = turn.termination
                    if status == "provider_error":
                        error = "provider returned a non-success terminal envelope"
                    break
                if purpose.is_source_submission:
                    if turn.calls or turn.termination != "complete":
                        raise ValueError(
                            "expected a completed structured source submission without tools"
                        )
                    if purpose == Purpose.SUBMIT_EDITS:
                        try:
                            edits = SourceEditsSubmission.model_validate_json(turn.text)
                        except ValidationError:
                            raise ValueError(
                                "model returned an invalid structured edits submission"
                            ) from None
                        source = apply_source_edits(workspace / variant.source, edits)
                    else:
                        try:
                            submission = SourceSubmission.model_validate_json(turn.text)
                        except ValidationError:
                            raise ValueError(
                                "model returned an invalid structured source submission"
                            ) from None
                        source = submission.source
                        if len(source.encode("utf-8")) > 262144:
                            raise ValueError("submission source too large (maximum 256 KiB)")
                        (workspace / variant.source).write_text(source, encoding="utf-8")
                    source_ready = True
                    assert revision is not None
                    (revision / "source.txt").write_text(source, encoding="utf-8")
                    (revision / "source.sha256").write_text(
                        hashlib.sha256(source.encode("utf-8")).hexdigest() + "\n"
                    )
                    public = public_feedback(
                        catalog, variant, source, sandbox, budget.program_seconds
                    )
                    (revision / "public-grade.json").write_text(
                        public.model_dump_json(indent=2) + "\n"
                    )
                    if round_index + 1 == budget.max_turns:
                        status = "completed"
                        break
                    if purpose == Purpose.SUBMIT_EDITS:
                        prompt = source_edits_feedback(
                            public, hashlib.sha256(source.encode()).hexdigest()
                        )
                    else:
                        prompt = json.dumps(
                            {
                                "public_feedback": public.model_dump(mode="json"),
                                "instruction": (
                                    "Review the full contract again and return the complete "
                                    "replacement source as JSON. "
                                    "Public examples do not exhaust the requirements. "
                                    "You may keep the source unchanged if it already satisfies "
                                    "the contract."
                                ),
                            }
                        )
                    continue
                if not turn.calls:
                    if plan.config.completion == "compile-gated":
                        remaining = budget.max_seconds - (
                            time.monotonic() - started - infrastructure_seconds
                        )
                        if remaining <= 0:
                            break
                        source = read_source(workspace / variant.source)
                        check_directory = (
                            destination / "compilation" / str(len(compilation_checks) + 1)
                        )
                        check_directory.mkdir(parents=True)
                        (check_directory / "source.txt").write_bytes(source.encode("utf-8"))
                        build = compile_submission(
                            catalog, variant, source, sandbox, min(40, remaining)
                        )
                        (check_directory / "build.json").write_text(
                            build.model_dump_json(indent=2) + "\n"
                        )
                        passed = build.status == "exited" and build.exit_code == 0
                        prompt = (
                            ""
                            if passed
                            else json.dumps(
                                {
                                    "compilation_feedback": {
                                        "build": build.model_dump(mode="json"),
                                        "source_sha256": hashlib.sha256(
                                            source.encode()
                                        ).hexdigest(),
                                    },
                                    "instruction": (
                                        "Completion is blocked: this revision did not pass its "
                                        "compiler or syntax check. Fix the source and submit "
                                        "again. This checks buildability only; no behavioral tests "
                                        "or correctness verdict were supplied."
                                    ),
                                }
                            )
                        )
                        compilation_checks.append(
                            CompilationCheck(
                                after_turn=round_index + 1,
                                source_sha256=hashlib.sha256(source.encode()).hexdigest(),
                                build=build,
                                feedback=prompt or None,
                            )
                        )
                        (destination / "compilation-checks.json").write_text(
                            "[" + ",".join(c.model_dump_json() for c in compilation_checks) + "]\n"
                        )
                        if not passed:
                            results = ()
                            continue
                    status = "completed"
                    break
                completed: list[ToolResult] = []
                for call in turn.calls:
                    remaining = budget.max_seconds - (
                        time.monotonic() - started - infrastructure_seconds
                    )
                    if remaining <= 0:
                        break
                    output = call.error
                    if output is None:
                        if editor is not None:
                            output = editor.perform(call.name, call.command)
                        else:
                            command = sandbox.run(
                                workspace,
                                call.command,
                                call.stdin,
                                timeout=min(budget.tool_seconds, remaining),
                            )
                            output = command.model_dump_json()
                    tools.append({"id": call.id, "command": call.command, "output": output})
                    (destination / "tools.json").write_text(json.dumps(tools, indent=2))
                    completed.append(ToolResult(id=call.id, output=output))
                results = tuple(completed)
            implementation_seconds = max(0, time.monotonic() - started - infrastructure_seconds)
            if purpose in (Purpose.IMPLEMENT, Purpose.EDIT_WORKSPACE) or (
                source_ready and status in ("completed", "budget_exhausted")
            ):
                source = read_source(workspace / variant.source)
                source_digest = hashlib.sha256(source.encode()).hexdigest()
                (destination / "submission.txt").write_text(source)
                evaluation = grade(catalog, variant, source, sandbox, budget.program_seconds)
    except ProviderBlocked:
        raise
    except ProviderError as failure:
        status, error = "provider_error", str(failure)
    except (ValueError, UnicodeError, OSError) as failure:
        status, error = "submission_error", str(failure)
    except RuntimeError as failure:
        status, error = "infrastructure_error", str(failure)
    finally:
        session.close()
        if session_group is not None:
            session_group.remove(session)
    # Failed requests remain part of the attempt, even when no turn could be decoded.
    (destination / "provider.json").write_text(json.dumps(session.trace, indent=2))
    known_usage = (
        bool(turns)
        and len(session.trace) == len(turns)
        and all(turn.usage is not None for turn in turns)
    )
    costs = [turn.usage.cost(config.pricing) for turn in turns if turn.usage is not None]
    result = AttemptResult(
        attempt=attempt,
        started_at=started_at,
        image=plan.image,
        catalog_digest=plan.catalog_digest,
        harness_digest=plan.harness_digest,
        prompt_digest=prompt_digest,
        source_digest=source_digest,
        status=status,
        error=error,
        turns=tuple(turns),
        tool_calls=len(tools),
        implementation_seconds=implementation_seconds
        or max(0, time.monotonic() - started - infrastructure_seconds),
        grade=evaluation,
        total_tokens=sum(turn.usage.total for turn in turns if turn.usage is not None)
        if known_usage
        else None,
        cost_usd=sum((cost for cost in costs if cost is not None), Decimal(0))
        if known_usage and all(cost is not None for cost in costs)
        else None,
        known_tokens=_reported_tokens(turns),
        known_cost_usd=sum((cost for cost in costs if cost is not None), Decimal(0))
        if config.pricing is not None
        else None,
        compilation_checks=tuple(compilation_checks),
        infrastructure_seconds=infrastructure_seconds,
    )
    (destination / "result.json").write_text(result.model_dump_json(indent=2) + "\n")
    return result
