# @feature reporting
# @spec docs/features/reporting.md
# @entrypoint project
# @boundary Frozen plans and saved CLI, source, compiler, and grading JSON are audited at input.
"""Project the Haiku feedback companion using saved evidence, without inference or execution."""

import argparse
import hashlib
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Literal
from zipfile import ZipFile

from pydantic import BaseModel, Field, JsonValue, TypeAdapter, model_validator

from langbench.catalog.models import ProblemDomain, Record, Representation, SpecimenLanguage
from langbench.catalog.store import Catalog
from langbench.execution.edits import read_editable_source
from langbench.execution.grading import Grade
from langbench.execution.sandbox import CommandResult
from langbench.execution.workspace import WorkspaceEditor
from langbench.experiments.plan import Attempt, Plan, tree_digest, validate_plan
from langbench.experiments.restoration import CompilationCheck, PendingAttempt
from langbench.experiments.results import read_results
from langbench.experiments.runner import AttemptResult
from langbench.providers.api import ProviderBlocked, ProviderError, Turn, WireUsage
from langbench.providers.claude_cli import ClaudeCliSession
from scripts.continuation_analysis import SavedSnapshot
from scripts.domain_analysis import (
    InputEvidence,
    MatchedStatistics,
    PairObservation,
    audit_grade,
    concordance,
    require,
)
from scripts.haiku_feedback_matrix import (
    CATALOG,
    CATALOG_SHA,
    CLAUDE,
    COMPANION_BUDGET,
    IMAGE,
    LANGUAGES,
    MODEL,
    REPRESENTATIONS,
)

Arm = Literal["raw", "checked"]
Scope = Literal["all", "language", "domain", "representation", "cell"]
Mode = Literal["partial", "final"]
TraceEligibility = Literal["accepted-only", "supplemental-terminal", "supplemental-output-limit"]
ARMS: tuple[Arm, ...] = ("raw", "checked")


class CliAccounting(Record):
    trace_available: bool = False
    requests: int = 0
    accepted_requests: int = 0
    reported_model_messages: int = 0
    unavailable_message_id_requests: int = 0
    known_tokens: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    cached_input_tokens: int = 0
    cache_write_tokens: int = 0
    unavailable_usage_requests: int = 0
    cli_estimated_usd: Decimal | None = None
    unavailable_estimate_requests: int = 0
    billed_usd: None = None


class Observation(Record):
    arm: Arm
    id: str
    plan_slot_id: str | None = None
    source_epoch: Literal["parent-retained", "child", "diagnostic-parent"] = "child"
    diagnostic_parent_id: str | None = None
    source_harness_digest: str | None = None
    supplemental_grade_sha256: str | None = None
    supplemental_termination: Literal["cli-output-token-limit"] | None = None
    task: str
    language: SpecimenLanguage
    domain: ProblemDomain
    representation: Representation
    repetition: int
    status: str
    recorded: bool
    graded: bool
    source_correct: bool | None
    program_outcome: str
    result_sha256: str | None = None
    source_sha256: str | None = None
    compilation_checks: int = 0
    failed_compilation_checks: int = 0
    final_source_compiled: bool | None = None
    implementation_seconds: float | None = None
    infrastructure_seconds: float | None = None
    accounting: CliAccounting = CliAccounting()


class Statistics(Record):
    scheduled: int
    recorded: int
    pending: int
    graded: int
    source_correct: int
    normal_completed: int
    normal_correct: int
    statuses: dict[str, int]
    program_outcomes: dict[str, int]
    compilation_checks: int
    failed_compilation_checks: int
    requests: int
    accepted_requests: int
    reported_model_messages: int
    unavailable_message_id_requests: int
    known_tokens: int
    input_tokens: int
    output_tokens: int
    cached_input_tokens: int
    cache_write_tokens: int
    unavailable_usage_requests: int
    unavailable_trace_rows: int
    cli_estimated_usd: Decimal | None
    unavailable_estimate_requests: int
    billed_usd: None = None
    implementation_seconds_subtotal: float
    infrastructure_seconds_subtotal: float


class Group(Record):
    scope: Scope
    value: str
    arm: Arm
    statistics: Statistics


class Contrast(Record):
    scope: Scope
    value: str
    statistics: MatchedStatistics
    scheduled_difference: str
    pairs: tuple[PairObservation, ...]


class Report(Record):
    schema_version: Literal[1] = 1
    snapshot_mode: Mode
    lineage_sha256: str | None = None
    diagnostics: tuple[Observation, ...] = ()
    diagnostic_accounting: Statistics | None = None
    raw_plan_sha256: str
    checked_plan_sha256: str
    totals: Statistics
    arms: dict[Arm, Statistics]
    groups: tuple[Group, ...]
    paired: tuple[Contrast, ...]
    interpretation: str
    model_program_and_nexus_calls: Literal[0] = 0


class Origin(Record):
    child_attempt_id: str
    parent_attempt_id: str
    result_path: Path
    result_sha256: str = Field(pattern="^[0-9a-f]{64}$")
    archive_path: Path
    archive_sha256: str = Field(pattern="^[0-9a-f]{64}$")
    parent_plan_path: Path | None = None
    parent_plan_sha256: str | None = Field(default=None, pattern="^[0-9a-f]{64}$")
    grade_path: Path | None = None
    grade_sha256: str | None = Field(default=None, pattern="^[0-9a-f]{64}$")
    source_path: Path | None = None
    source_sha256: str | None = Field(default=None, pattern="^[0-9a-f]{64}$")
    supplemental_termination: Literal["cli-output-token-limit"] | None = None

    @model_validator(mode="after")
    def complete_bindings(self) -> "Origin":
        if (self.parent_plan_path is None) != (self.parent_plan_sha256 is None):
            raise ValueError("Parent plan path and hash must be supplied together")
        supplied = sum(
            value is not None
            for value in (self.grade_path, self.grade_sha256, self.source_path, self.source_sha256)
        )
        if supplied not in (0, 4) or (self.supplemental_termination is not None and supplied != 4):
            raise ValueError("Supplemental grade and source paths/hashes must be supplied together")
        return self


class LineageArm(BaseModel):
    parent_plan_path: Path
    parent_plan_sha256: str = Field(pattern="^[0-9a-f]{64}$")
    child_plan_path: Path
    child_plan_sha256: str = Field(pattern="^[0-9a-f]{64}$")
    retained: tuple[Origin, ...]
    diagnostic_parent_attempts: tuple[Origin, ...]


class Lineage(BaseModel):
    arms: dict[Arm, LineageArm]


class _Exchange(BaseModel):
    request: str
    output_token_cap: int = Field(gt=0)
    events: list[dict[str, JsonValue]] = []
    exit_code: int | None = None
    failure: str | None = None


class _Message(BaseModel):
    role: str
    content: JsonValue


class _Packet(BaseModel):
    messages: list[_Message]


class _AssistantIdentity(BaseModel):
    model: str
    id: str | None = None


class _Result(BaseModel):
    is_error: bool
    subtype: str
    usage: WireUsage | None = None
    modelUsage: dict[str, JsonValue] = {}
    total_cost_usd: Decimal | None = Field(default=None, ge=0, allow_inf_nan=False)


def _scope_values(row: Observation) -> tuple[tuple[Scope, str], ...]:
    return (
        ("all", "all"),
        ("language", str(row.language)),
        ("domain", str(row.domain)),
        ("representation", str(row.representation)),
        ("cell", f"{row.domain}/{row.language}/{row.representation}"),
    )


def _tool_inventory(events: list[dict[str, JsonValue]], model: str) -> None:
    for event in events:
        if event.get("type") == "system" and event.get("subtype") == "init":
            plugins = event.get("plugins", [])
            require(
                event.get("model") == model
                and event.get("apiKeySource") == "none"
                and event.get("tools") == ["StructuredOutput"]
                and event.get("mcp_servers") == []
                and event.get("skills") == []
                and isinstance(plugins, list)
                and all(
                    isinstance(plugin, dict)
                    and plugin.get("path") == "builtin"
                    and str(plugin.get("source", "")).endswith("@builtin")
                    for plugin in plugins
                ),
                "Unexpected Claude model, route, or tool inventory",
            )


def audit_trace(
    path: Path,
    model: str,
    turns: tuple[Turn, ...],
    inputs: SavedSnapshot,
    eligibility: TraceEligibility = "accepted-only",
) -> CliAccounting:
    if not path.exists():
        require(not turns, "Accepted turns lack a provider trace")
        return CliAccounting()
    trace = TypeAdapter(tuple[_Exchange, ...]).validate_json(inputs.read(path))
    input_tokens = output_tokens = cached = writes = unknown_usage = unknown_estimate = 0
    estimates: list[Decimal] = []
    accepted: list[Turn] = []
    retrospective_completions = 0
    model_messages = missing_message_ids = 0
    for request_index, exchange in enumerate(trace):
        _Packet.model_validate_json(exchange.request)
        _tool_inventory(exchange.events, model)
        assistants = [
            _AssistantIdentity.model_validate(event.get("message"))
            for event in exchange.events
            if event.get("type") == "assistant"
        ]
        real_messages = [message for message in assistants if message.model == model]
        identities = {message.id for message in real_messages if message.id is not None}
        model_messages += len(identities)
        missing_message_ids += not real_messages or any(
            message.id is None for message in real_messages
        )
        replies = [event for event in exchange.events if event.get("type") == "result"]
        require(len(replies) <= 1, "Claude exchange contains multiple result totals")
        result = _Result.model_validate(replies[0]) if replies else None
        if result is not None:
            require(
                not result.modelUsage or set(result.modelUsage) == {model},
                "Claude result reports a different served model",
            )
        usage = result.usage if result is not None else None
        if usage is None:
            unknown_usage += 1
        else:
            input_tokens += (
                usage.input_tokens
                + usage.cache_read_input_tokens
                + usage.cache_creation_input_tokens
            )
            output_tokens += usage.output_tokens
            cached += usage.cache_read_input_tokens
            writes += usage.cache_creation_input_tokens
        if result is None or result.total_cost_usd is None:
            unknown_estimate += 1
        else:
            estimates.append(result.total_cost_usd)
        if result is not None:
            try:
                decoded = ClaudeCliSession.decode_turn(
                    exchange.events, model, exchange.exit_code or 0
                )
            except ProviderBlocked:
                continue
            except ProviderError:
                require(result.is_error, "Accepted Claude response could not be audited")
                continue
            expected = turns[len(accepted)] if len(accepted) < len(turns) else None
            if expected is not None:
                if expected.cumulative_tokens is not None:
                    require(
                        expected.cumulative_tokens == input_tokens + output_tokens,
                        "Claude cumulative recovery counter differs from known wire usage",
                    )
                    decoded = decoded.model_copy(
                        update={"cumulative_tokens": expected.cumulative_tokens}
                    )
                decoded = decoded.model_copy(
                    update={"infrastructure_seconds": expected.infrastructure_seconds}
                )
            if decoded == expected:
                accepted.append(decoded)
            else:
                # The held earlier adapter rejected native requests at its provider boundary.
                # A revised adapter can represent the same response as deterministic tool feedback.
                retrospective = (
                    request_index == len(trace) - 1
                    and not decoded.calls
                    and (
                        (
                            eligibility == "supplemental-terminal"
                            and decoded.termination == "complete"
                            and not result.is_error
                        )
                        or (
                            eligibility == "supplemental-output-limit"
                            and decoded.termination == "truncated"
                            and decoded.stop_detail == "cli-output-token-limit"
                        )
                    )
                )
                require(
                    expected is None and (result.is_error or retrospective),
                    "Normalized Claude response differs from the accepted turn",
                )
                retrospective_completions += retrospective
    require(tuple(accepted) == turns, "Normalized turns differ from saved Claude responses")
    require(
        eligibility == "accepted-only" or retrospective_completions == 1,
        "Supplemental grading lacks one bound final model completion",
    )
    return CliAccounting(
        trace_available=True,
        requests=len(trace),
        accepted_requests=len(accepted),
        reported_model_messages=model_messages,
        unavailable_message_id_requests=missing_message_ids,
        known_tokens=input_tokens + output_tokens,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        cached_input_tokens=cached,
        cache_write_tokens=writes,
        unavailable_usage_requests=unknown_usage,
        cli_estimated_usd=sum(estimates, Decimal(0)) if estimates else None,
        unavailable_estimate_requests=unknown_estimate,
    )


def observe(
    arm: Arm,
    plan: Plan,
    attempt: Attempt,
    results: Path,
    catalog: Catalog,
    inputs: SavedSnapshot,
    supplement: Origin | None = None,
) -> Observation:
    variant = catalog.variant(attempt.variant)
    task = catalog.task(variant.task)
    require(
        task.domain is not None
        and attempt.domain == task.domain
        and variant.representation is not None,
        "Explicit domain and representation must match the frozen specimen",
    )
    assert task.domain is not None and variant.representation is not None
    directory = results / attempt.id
    result_path, pending_path = directory / "result.json", directory / "pending-state.json"
    require(
        not (result_path.exists() and pending_path.exists()),
        "Terminal result overlaps a pending checkpoint",
    )
    result = (
        AttemptResult.model_validate_json(inputs.read(result_path))
        if result_path.exists()
        else None
    )
    pending = (
        PendingAttempt.model_validate_json(inputs.read(pending_path))
        if pending_path.exists()
        else None
    )
    saved = result or pending
    if saved is not None:
        require(
            (saved.attempt, saved.image, saved.catalog_digest, saved.harness_digest)
            == (attempt, plan.image, plan.catalog_digest, plan.harness_digest),
            "Saved result or checkpoint differs from its frozen attempt",
        )
    turns_path = directory / "turns.json"
    turns = (
        result.turns
        if result is not None
        else TypeAdapter(tuple[Turn, ...]).validate_json(inputs.read(turns_path))
        if turns_path.exists()
        else ()
    )
    account = audit_trace(
        directory / "provider.json",
        plan.config.models[attempt.model].model,
        turns,
        inputs,
        "supplemental-output-limit"
        if supplement is not None and supplement.supplemental_termination is not None
        else "supplemental-terminal"
        if supplement is not None and supplement.grade_path is not None
        else "accepted-only",
    )
    if result is not None:
        require(account.trace_available, "Terminal result lacks a saved provider trace")
        require(
            result.cost_usd is None and result.known_cost_usd is None,
            "Subscription attempt unexpectedly declares billed dollar cost",
        )
        if result.total_tokens is not None:
            require(
                account.unavailable_usage_requests == 0
                and account.requests == len(turns)
                and result.total_tokens == account.known_tokens,
                "Complete token total differs from CLI request usage",
            )
    source_hash = None
    if result is not None and result.source_digest is not None:
        source_hash = hashlib.sha256(inputs.read(directory / "submission.txt")).hexdigest()
        require(source_hash == result.source_digest, "Saved submission source hash differs")
    require(
        result is None or result.grade is None or source_hash is not None,
        "Saved grade lacks its exact submitted source",
    )
    grade_result = result
    if supplement is not None and supplement.grade_path is not None:
        require(
            result is not None and result.status == "provider_error" and result.grade is None,
            "Supplemental grade must preserve an ungraded provider-error observation",
        )
        assert result is not None
        assert supplement.source_path is not None
        require(
            supplement.grade_path.is_absolute()
            and supplement.source_path.is_absolute()
            and hashlib.sha256(inputs.read(supplement.grade_path)).hexdigest()
            == supplement.grade_sha256
            and hashlib.sha256(inputs.read(supplement.source_path)).hexdigest()
            == supplement.source_sha256,
            "Supplemental grade or source hash/path binding differs",
        )
        source_hash = supplement.source_sha256
        with TemporaryDirectory(prefix="haiku-supplement-replay-") as temporary:
            workspace = Path(temporary) / "work"
            catalog.materialize(variant, workspace)
            editor = WorkspaceEditor(
                workspace, variant.source, plan.config.budget.runtime_output_bytes
            )
            for turn in turns:
                for call in turn.calls:
                    if call.error is None:
                        editor.perform(call.name, call.command)
            replayed = read_editable_source(workspace / variant.source).encode("utf-8")
        require(
            hashlib.sha256(replayed).hexdigest() == source_hash,
            "Supplemental grade does not bind the replayed source from accepted file operations",
        )
        supplemental_grade = Grade.model_validate_json(inputs.read(supplement.grade_path))
        grade_result = result.model_copy(
            update={"grade": supplemental_grade, "source_digest": source_hash}
        )
    checks = saved.compilation_checks if saved is not None else ()
    require(arm == "checked" or not checks, "Raw attempt contains automatic compiler feedback")
    if checks:
        require(
            TypeAdapter(tuple[CompilationCheck, ...]).validate_json(
                inputs.read(directory / "compilation-checks.json")
            )
            == checks,
            "Compiler check transcript differs from the saved attempt",
        )
        for index, check in enumerate(checks, 1):
            folder = directory / "compilation" / str(index)
            require(
                check.after_turn <= len(turns)
                and hashlib.sha256(inputs.read(folder / "source.txt")).hexdigest()
                == check.source_sha256
                and CommandResult.model_validate_json(inputs.read(folder / "build.json"))
                == check.build,
                "Compiler check lacks its bound source or build evidence",
            )
    final_compiled = bool(
        checks
        and checks[-1].build.status == "exited"
        and checks[-1].build.exit_code == 0
        and checks[-1].source_sha256 == source_hash
    )
    if arm == "checked" and result is not None and result.status == "completed":
        require(final_compiled, "Normal checked completion lacks a passing final-source build")
    outcome = (
        audit_grade(grade_result, catalog, attempt) if grade_result is not None else "ungraded"
    )
    status = (
        result.status
        if result is not None
        else "provider-blocked"
        if pending is not None
        else "pending-active"
        if directory.exists()
        else "pending"
    )
    return Observation(
        arm=arm,
        id=attempt.id,
        plan_slot_id=attempt.id,
        source_harness_digest=plan.harness_digest,
        supplemental_grade_sha256=supplement.grade_sha256 if supplement is not None else None,
        supplemental_termination=supplement.supplemental_termination
        if supplement is not None
        else None,
        task=task.id,
        language=variant.language,
        domain=task.domain,
        representation=variant.representation,
        repetition=attempt.repetition,
        status=status,
        recorded=result is not None,
        graded=grade_result is not None and grade_result.grade is not None,
        source_correct=outcome == "exact_success"
        if grade_result is not None and grade_result.grade is not None
        else None,
        program_outcome=outcome,
        result_sha256=hashlib.sha256(inputs.read(result_path)).hexdigest()
        if result is not None
        else None,
        source_sha256=source_hash,
        compilation_checks=len(checks),
        failed_compilation_checks=sum(
            check.build.status != "exited" or check.build.exit_code != 0 for check in checks
        ),
        final_source_compiled=final_compiled if checks else None,
        implementation_seconds=saved.implementation_seconds if saved is not None else None,
        infrastructure_seconds=saved.infrastructure_seconds if saved is not None else None,
        accounting=account,
    )


def summarize(rows: list[Observation]) -> Statistics:
    estimates = [r.accounting.cli_estimated_usd for r in rows]
    reported_estimates = [value for value in estimates if value is not None]
    return Statistics(
        scheduled=len(rows),
        recorded=sum(r.recorded for r in rows),
        pending=sum(not r.recorded for r in rows),
        graded=sum(r.graded for r in rows),
        source_correct=sum(r.source_correct is True for r in rows),
        normal_completed=sum(r.status == "completed" for r in rows),
        normal_correct=sum(r.status == "completed" and r.source_correct is True for r in rows),
        statuses=dict(Counter(r.status for r in rows)),
        program_outcomes=dict(Counter(r.program_outcome for r in rows)),
        compilation_checks=sum(r.compilation_checks for r in rows),
        failed_compilation_checks=sum(r.failed_compilation_checks for r in rows),
        requests=sum(r.accounting.requests for r in rows),
        accepted_requests=sum(r.accounting.accepted_requests for r in rows),
        reported_model_messages=sum(r.accounting.reported_model_messages for r in rows),
        unavailable_message_id_requests=sum(
            r.accounting.unavailable_message_id_requests for r in rows
        ),
        known_tokens=sum(r.accounting.known_tokens for r in rows),
        input_tokens=sum(r.accounting.input_tokens for r in rows),
        output_tokens=sum(r.accounting.output_tokens for r in rows),
        cached_input_tokens=sum(r.accounting.cached_input_tokens for r in rows),
        cache_write_tokens=sum(r.accounting.cache_write_tokens for r in rows),
        unavailable_usage_requests=sum(r.accounting.unavailable_usage_requests for r in rows),
        unavailable_trace_rows=sum(not r.accounting.trace_available for r in rows),
        cli_estimated_usd=sum(reported_estimates, Decimal(0)) if reported_estimates else None,
        unavailable_estimate_requests=sum(r.accounting.unavailable_estimate_requests for r in rows),
        implementation_seconds_subtotal=sum(r.implementation_seconds or 0 for r in rows),
        infrastructure_seconds_subtotal=sum(r.infrastructure_seconds or 0 for r in rows),
    )


def compare(rows: list[Observation]) -> tuple[Contrast, ...]:
    groups: dict[tuple[Scope, str], list[Observation]] = defaultdict(list)
    for row in rows:
        for group_key in _scope_values(row):
            groups[group_key].append(row)
    contrasts = []
    for (scope, value), members in sorted(groups.items()):
        arms: dict[Arm, dict[tuple[str, str, str, int], Observation]] = {
            "raw": {},
            "checked": {},
        }
        for row in members:
            key = (row.task, str(row.language), str(row.representation), row.repetition)
            require(key not in arms[row.arm], "Duplicate exact paired coordinate")
            arms[row.arm][key] = row
        require(arms["raw"].keys() == arms["checked"].keys(), "Unmatched feedback coordinates")
        pairs = [
            PairObservation(
                task=left.task,
                repetition=left.repetition,
                left_id=left.id,
                right_id=arms["raw"][key].id,
                left_correct=left.source_correct,
                right_correct=arms["raw"][key].source_correct,
                both_normal=left.status == arms["raw"][key].status == "completed",
            )
            for key, left in sorted(arms["checked"].items())
        ]
        graded = [p for p in pairs if p.left_correct is not None and p.right_correct is not None]
        difference = sum(p.left_correct is True for p in pairs) - sum(
            p.right_correct is True for p in pairs
        )
        contrasts.append(
            Contrast(
                scope=scope,
                value=value,
                statistics=MatchedStatistics(
                    scheduled_pairs=len(pairs),
                    unavailable_pairs=len(pairs) - len(graded),
                    both_normally_completed=sum(p.both_normal for p in pairs),
                    both_graded=concordance(graded),
                    both_normal_and_graded=concordance([p for p in graded if p.both_normal]),
                ),
                scheduled_difference=f"{difference}/{len(pairs)}",
                pairs=tuple(pairs),
            )
        )
    return tuple(contrasts)


def _inventory(directory: Path, identifiers: set[str]) -> tuple[str, ...]:
    if not directory.exists():
        return ()
    recorded: list[str] = []
    for folder in directory.iterdir():
        if not folder.is_dir() or folder.name == "_definition":
            continue
        has_evidence = any(
            (folder / name).exists()
            for name in ("provider.json", "result.json", "pending-state.json")
        )
        require(not has_evidence or folder.name in identifiers, "Foreign attempt evidence")
        if folder.name in identifiers:
            require(not folder.is_symlink(), "Attempt evidence cannot be a symlink")
            recorded.extend(str(p) for p in folder.rglob("*") if p.is_file())
    return tuple(sorted(recorded))


def _markdown(report: Report) -> str:
    rows = [
        "# Haiku 5.5 compiler feedback companion",
        "",
        f"Snapshot mode is {report.snapshot_mode}. Recorded {report.totals.recorded}/"
        f"{report.totals.scheduled} attempts, with {report.totals.graded} graded and "
        f"{report.totals.pending} pending.",
        "",
        "| Language | Raw correct / scheduled | Checked correct / scheduled | "
        "Both graded pairs | Checked minus raw |",
        "| --- | --- | --- | --- | --- |",
    ]
    for contrast in report.paired:
        if contrast.scope != "language":
            continue
        groups = {
            group.arm: group.statistics
            for group in report.groups
            if group.scope == "language" and group.value == contrast.value
        }
        raw, checked = groups["raw"], groups["checked"]
        rows.append(
            f"| {contrast.value} | {raw.source_correct}/{raw.scheduled} | "
            f"{checked.source_correct}/{checked.scheduled} | "
            f"{contrast.statistics.both_graded.pairs} | {contrast.scheduled_difference} |"
        )
    rows.extend(
        (
            "",
            f"Saved CLI exchanges report {report.totals.known_tokens} inclusive tokens across "
            f"{report.totals.requests} CLI requests. The trace reports "
            f"{report.totals.reported_model_messages} model message IDs. IDs are unavailable "
            f"for {report.totals.unavailable_message_id_requests} requests. "
            "A CLI request can retry model inference internally. Usage is unavailable for "
            f"{report.totals.unavailable_usage_requests} requests. Billed USD is unavailable.",
            "",
            "The CLI API-equivalent estimate subtotal is "
            f"{report.totals.cli_estimated_usd}, with "
            f"{report.totals.unavailable_estimate_requests} missing request estimates.",
            "",
            f"Retained pilot observations use their actual parent attempt IDs. "
            f"{len(report.diagnostics)} invalid harness observations are preserved in the "
            "diagnostics field with their own accounting and replacement coordinates.",
            "",
            report.interpretation,
            "",
        )
    )
    return "\n".join(rows)


def validate_pair(raw: Plan, checked: Plan, catalog: Catalog) -> None:
    require(tree_digest(catalog.root) == CATALOG_SHA, "Catalog differs from held Haiku cases")
    expected = {
        (f"{task.id}/{language}/{style}", MODEL, repetition)
        for task in catalog.tasks
        for language in LANGUAGES
        for style in REPRESENTATIONS
        for repetition in range(3)
    }
    require(
        len(catalog.tasks) == 20
        and sum(task.domain == "business" for task in catalog.tasks) == 10
        and sum(task.domain == "cs" for task in catalog.tasks) == 10,
        "Expected the held ten business and ten CS families",
    )
    for plan, completion in ((raw, "model-stop"), (checked, "compile-gated")):
        validate_plan(plan, catalog)
        require(
            plan.image == IMAGE
            and plan.config.interaction == "workspace-edit"
            and plan.config.completion == completion
            and plan.config.repetitions == 3
            and plan.config.budget == COMPANION_BUDGET
            and {
                label: model.model_dump(exclude_none=True)
                for label, model in plan.config.models.items()
            }
            == {MODEL: CLAUDE}
            and len(plan.attempts) == len(expected) == 600
            and {(a.variant, a.model, a.repetition) for a in plan.attempts} == expected
            and all(
                a.domain == catalog.task(catalog.variant(a.variant).task).domain
                for a in plan.attempts
            ),
            "Haiku plan differs from the declared full factor population or instrument",
        )
    require(
        raw.config.model_dump(exclude={"name", "completion"})
        == checked.config.model_dump(exclude={"name", "completion"})
        and raw.harness_digest == checked.harness_digest
        and len({a.id for plan in (raw, checked) for a in plan.attempts}) == 1200,
        "Matched arms differ beyond the completion policy",
    )


def bind_origin(
    origin: Origin, parent: Plan, child: Plan, inputs: SavedSnapshot
) -> tuple[Attempt, Attempt]:
    old = next((a for a in parent.attempts if a.id == origin.parent_attempt_id), None)
    new = next((a for a in child.attempts if a.id == origin.child_attempt_id), None)
    require(
        old is not None
        and new is not None
        and (old.variant, old.model, old.repetition, old.domain)
        == (new.variant, new.model, new.repetition, new.domain),
        "Lineage origin does not match its exact factor coordinate",
    )
    assert old is not None and new is not None
    require(
        origin.result_path.is_absolute()
        and origin.archive_path.is_absolute()
        and origin.result_path.name == "result.json"
        and origin.result_path.parent.name == old.id
        and origin.archive_path == origin.result_path.with_name("nexus-evidence.zip")
        and hashlib.sha256(inputs.read(origin.result_path)).hexdigest() == origin.result_sha256
        and hashlib.sha256(inputs.read(origin.archive_path)).hexdigest() == origin.archive_sha256,
        "Lineage result or archive hash/path binding differs",
    )
    with ZipFile(origin.archive_path) as archive:
        names = archive.namelist()
        require(
            len(names) == len(set(names)) and archive.testzip() is None,
            "Lineage archive is corrupt or duplicates members",
        )
        members = [name for name in names if name.startswith("attempt/")]
        require("attempt/result.json" in members, "Lineage archive lacks its result")
        for name in members:
            relative = Path(name.removeprefix("attempt/"))
            require(
                not relative.is_absolute() and ".." not in relative.parts,
                "Unsafe archived evidence path",
            )
            require(
                archive.read(name) == inputs.read(origin.result_path.parent / relative),
                "Lineage archive and local attempt evidence differ",
            )
    return old, new


def _compatible_epoch(parent: Plan, child: Plan) -> None:
    require(
        parent.config.model_dump(exclude={"name"}) == child.config.model_dump(exclude={"name"})
        and parent.image == child.image
        and parent.catalog_digest == child.catalog_digest
        and parent.harness_digest != child.harness_digest
        and [(a.variant, a.model, a.repetition) for a in parent.attempts]
        == [(a.variant, a.model, a.repetition) for a in child.attempts],
        "Lineage parent and child differ beyond the source epoch and name",
    )


def _origin_plan(origin: Origin, parent: Plan, child: Plan, inputs: SavedSnapshot) -> Plan:
    if origin.parent_plan_path is None:
        return parent
    require(
        origin.parent_plan_path.is_absolute()
        and hashlib.sha256(inputs.read(origin.parent_plan_path)).hexdigest()
        == origin.parent_plan_sha256,
        "Per-observation parent plan hash/path binding differs",
    )
    selected = Plan.model_validate_json(inputs.read(origin.parent_plan_path))
    _compatible_epoch(selected, child)
    return selected


def _lineage_arm(
    bindings: LineageArm, child: Plan, child_path: Path, inputs: SavedSnapshot
) -> Plan:
    require(
        bindings.parent_plan_path.is_absolute()
        and bindings.child_plan_path.resolve() == child_path.resolve()
        and hashlib.sha256(inputs.read(bindings.parent_plan_path)).hexdigest()
        == bindings.parent_plan_sha256
        and hashlib.sha256(inputs.read(child_path)).hexdigest() == bindings.child_plan_sha256,
        "Lineage plan bindings differ",
    )
    parent = Plan.model_validate_json(inputs.read(bindings.parent_plan_path))
    _compatible_epoch(parent, child)
    origins = (*bindings.retained, *bindings.diagnostic_parent_attempts)
    require(
        len({o.child_attempt_id for o in bindings.retained}) == len(bindings.retained)
        and len({o.parent_attempt_id for o in origins}) == len(origins),
        "Duplicate retained or diagnostic lineage observation",
    )
    plans = {bindings.parent_plan_path.resolve(): parent}
    expected: dict[Path, set[str]] = defaultdict(set)
    expected[bindings.parent_plan_path.resolve()] = set()
    for origin in origins:
        origin_plan = _origin_plan(origin, parent, child, inputs)
        path = (origin.parent_plan_path or bindings.parent_plan_path).resolve()
        plans[path] = origin_plan
        expected[path].add(origin.parent_attempt_id)
    for path, selected in expected.items():
        parent_results = read_results(plans[path], path.parent / "attempts")
        require(
            {r.attempt.id for r in parent_results} == selected,
            "Lineage omits a terminal parent observation",
        )
    return parent


def project(
    root: Path, output: Path, mode: Mode = "final", lineage_path: Path | None = None
) -> Report:
    require(not output.exists(), "Projection output already exists")
    raw_plan = root / "raw/plan.json"
    checked_plan = root / "checked/plan.json"
    inputs = SavedSnapshot()
    catalog = Catalog(CATALOG)
    plans = {arm: Plan.model_validate_json(inputs.read(root / arm / "plan.json")) for arm in ARMS}
    validate_pair(plans["raw"], plans["checked"], catalog)
    lineage = (
        Lineage.model_validate_json(inputs.read(lineage_path)) if lineage_path is not None else None
    )
    if lineage is not None:
        require(lineage.arms.keys() == {"raw", "checked"}, "Lineage must bind both feedback arms")
    rows: list[Observation] = []
    diagnostics: list[Observation] = []
    inventories = {}
    for arm in ARMS:
        plan = plans[arm]
        directory = root / arm / "attempts"
        identifiers = {a.id for a in plan.attempts}
        inventories[arm] = _inventory(directory, identifiers)
        retained: dict[str, Observation] = {}
        diagnostic_ids: dict[str, str] = {}
        if lineage is not None:
            bindings = lineage.arms[arm]
            parent = _lineage_arm(bindings, plan, root / arm / "plan.json", inputs)
            for origin in (*bindings.retained, *bindings.diagnostic_parent_attempts):
                actual_parent = _origin_plan(origin, parent, plan, inputs)
                old, new = bind_origin(origin, actual_parent, plan, inputs)
                parent_row = observe(
                    arm,
                    actual_parent,
                    old,
                    origin.result_path.parent.parent,
                    catalog,
                    inputs,
                    origin,
                )
                if origin in bindings.retained:
                    require(
                        not (directory / new.id).exists(),
                        "A retained pilot slot was executed again in the child epoch",
                    )
                    retained[new.id] = parent_row.model_copy(
                        update={"plan_slot_id": new.id, "source_epoch": "parent-retained"}
                    )
                else:
                    require(
                        parent_row.status == "provider_error" and not parent_row.graded,
                        "Diagnostic correction excludes a graded or nonprovider parent outcome",
                    )
                    diagnostics.append(
                        parent_row.model_copy(update={"source_epoch": "diagnostic-parent"})
                    )
                    diagnostic_ids[new.id] = old.id
        for attempt in plan.attempts:
            row = retained.get(attempt.id)
            if row is not None and attempt.id in diagnostic_ids:
                row = row.model_copy(update={"diagnostic_parent_id": diagnostic_ids[attempt.id]})
            if row is None:
                row = observe(arm, plan, attempt, directory, catalog, inputs).model_copy(
                    update={"diagnostic_parent_id": diagnostic_ids.get(attempt.id)}
                )
            rows.append(row)
    totals = summarize(rows)
    require(
        mode == "partial" or (totals.scheduled == totals.recorded == 1200),
        "Final Haiku report requires all 1,200 recorded attempts",
    )
    groups: dict[tuple[Scope, str, Arm], list[Observation]] = defaultdict(list)
    for row in rows:
        for scope, value in _scope_values(row):
            groups[scope, value, row.arm].append(row)
    report = Report(
        snapshot_mode=mode,
        lineage_sha256=hashlib.sha256(inputs.read(lineage_path)).hexdigest()
        if lineage_path is not None
        else None,
        diagnostics=tuple(diagnostics),
        diagnostic_accounting=summarize(diagnostics) if diagnostics else None,
        raw_plan_sha256=hashlib.sha256(inputs.read(raw_plan)).hexdigest(),
        checked_plan_sha256=hashlib.sha256(inputs.read(checked_plan)).hexdigest(),
        totals=totals,
        arms={arm: summarize([r for r in rows if r.arm == arm]) for arm in ARMS},
        groups=tuple(
            Group(scope=scope, value=value, arm=arm, statistics=summarize(members))
            for (scope, value, arm), members in sorted(groups.items())
        ),
        paired=compare(rows),
        interpretation=(
            "Correctness uses every scheduled slot, retaining pending and ungraded outcomes. "
            "Feedback differences are checked minus raw within the same task, language, "
            "representation, model and repetition. Retained pilot and corrected source epochs "
            "are explicit in the lineage. Both arms use identical file tools, "
            "budgets and runtime. Cases and repetitions share task families. Pending or "
            "ungraded pairs cannot establish a feedback effect. Subscription charges are "
            "unavailable; client estimates do not establish billed cost."
        ),
    )
    for evidence in tuple(inputs.files.values()):
        inputs.read(Path(evidence.path))
    for arm in ARMS:
        ids = {a.id for a in plans[arm].attempts}
        require(
            _inventory(root / arm / "attempts", ids) == inventories[arm],
            "Attempt inventory changed during projection; use a stable snapshot",
        )
    output.mkdir(parents=True)
    (output / "report.json").write_text(report.model_dump_json(indent=2) + "\n")
    (output / "report.md").write_text(_markdown(report))
    (output / "attempts.json").write_bytes(
        TypeAdapter(list[Observation]).dump_json(rows, indent=2) + b"\n"
    )
    (output / "inputs.json").write_bytes(
        TypeAdapter(list[InputEvidence]).dump_json(
            sorted(inputs.files.values(), key=lambda item: item.path), indent=2
        )
        + b"\n"
    )
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--partial", action="store_true")
    parser.add_argument("--lineage", type=Path)
    args = parser.parse_args()
    try:
        report = project(
            args.root, args.output, "partial" if args.partial else "final", args.lineage
        )
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(f"{report.snapshot_mode}: {report.totals.recorded}/{report.totals.scheduled} recorded")


if __name__ == "__main__":
    main()
