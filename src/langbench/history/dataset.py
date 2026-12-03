# @feature history
# @spec docs/features/history.md
# @entrypoint export_dataset
# @boundary Historical JSON formats decode into explicit measurement-only projections here.
"""Portable measurements without solver programs, conversations, credentials or Nexus."""

import hashlib
import json
import os
from collections import Counter, defaultdict
from collections.abc import Iterator
from decimal import Decimal
from enum import StrEnum
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Literal, TypeAlias, cast
from urllib.parse import urlsplit, urlunsplit

from pydantic import BaseModel, ConfigDict, TypeAdapter

from langbench.catalog.models import Record
from langbench.execution.grading import CaseResult
from langbench.experiments.plan import Attempt, Budget, Plan
from langbench.providers.api import (
    CodexRuntime,
    ModelConfig,
    OpenRouterRouting,
    Pricing,
    RecoveryPolicy,
)

SHARD_BYTES = 8 * 1024 * 1024
ExactJson: TypeAlias = (
    dict[str, "ExactJson"] | list["ExactJson"] | str | bool | int | float | Decimal | None
)


def _json(raw: bytes) -> ExactJson:
    # Preserve numeric fee lexemes before typed decoding.
    return cast(ExactJson, json.loads(raw, parse_float=Decimal))


Table = Literal[
    "plans",
    "slots",
    "attempts",
    "turns",
    "cases",
    "checks",
    "requests",
    "native-events",
    "pending",
    "native-processes",
    "judges",
    "projections",
    "lineage",
    "sources",
    "trace-snapshots",
    "saved-grades",
    "saved-processes",
    "runs",
    "closures",
]


class Boundary(BaseModel):
    model_config = ConfigDict(extra="ignore")


class FileDigest(Record):
    path: str
    sha256: str
    bytes: int


class Shard(FileDigest):
    table: str
    rows: int


class DatasetCounts(Record):
    attempt_versions: int
    attempt_ids: int
    physical_attempt_files: int
    plans: int
    planned_slots: int
    unique_planned_ids: int
    native_processes: int
    pending_snapshots: int
    judges: int
    unmapped_attempt_versions: int


class DatasetManifest(Record):
    schema_version: Literal[1] = 1
    source_directory_name: str
    counts: DatasetCounts
    table_rows: dict[str, int]
    files: tuple[Shard, ...]
    disclosures: tuple[str, ...]


class RunArm(Boundary):
    label: str
    plan: str
    scheduled: int


class RunInput(Boundary):
    run_id: str
    recipe: str
    publication: Literal["local"]
    started_at: str
    catalog: str
    image: str | None = None
    workers: int
    subscription_runtime: Literal["pinned", "installed"]
    arms: tuple[RunArm, ...]
    historical_instruments: dict[str, ModelConfig] = {}
    api_spend_limit: Decimal | None = None
    runner_sha256: str | None = None


class RunMeasurement(Record):
    source: FileDigest
    run_id: str
    recipe: str
    publication: Literal["local"]
    started_at: str
    catalog_name: str
    image: str | None
    workers: int
    subscription_runtime: Literal["pinned", "installed"]
    arms: tuple[RunArm, ...]
    historical_instruments: dict[str, "SafeModel"]
    api_spend_limit: Decimal | None
    runner_sha256: str | None


class ClosureInput(Boundary):
    run_id: str | None = None
    finished_at: str | None = None
    state: str | None = None
    scheduled: int
    recorded: int
    pending: int
    archived: int | None = None
    statuses: dict[str, int] | None = None
    complete: bool | None = None
    all_invocations_closed: bool | None = None
    key_usage_delta_usd: Decimal | None = None


class ClosureMeasurement(ClosureInput):
    source: FileDigest


class SafeModel(Record):
    provider: str
    model: str
    endpoint: str | None
    reasoning_effort: str | None
    pricing: Pricing | None
    runtime: CodexRuntime | None
    openrouter: OpenRouterRouting | None
    recovery: RecoveryPolicy | None


def _model(config: ModelConfig) -> SafeModel:
    endpoint = None
    if config.endpoint is not None:
        uri = urlsplit(config.endpoint)
        host = uri.hostname or ""
        endpoint = urlunsplit(
            (uri.scheme, host + (f":{uri.port}" if uri.port else ""), uri.path, "", "")
        )
    runtime = config.codex or config.claude_cli
    return SafeModel(
        provider=config.provider,
        model=config.model,
        endpoint=endpoint,
        reasoning_effort=config.reasoning_effort,
        pricing=config.pricing,
        runtime=runtime,
        openrouter=config.openrouter,
        recovery=config.recovery,
    )


class Configuration(Record):
    name: str
    interaction: str
    completion: str
    models: dict[str, SafeModel]
    repetitions: int
    parallelism: int
    seed: int
    variants: tuple[str, ...]
    budget: Budget


class PlanMeasurement(Record):
    plan_sha256: str
    source_aliases: tuple[str, ...]
    config: Configuration
    image: str
    catalog_digest: str
    harness_digest: str


class SlotMeasurement(Record):
    plan_sha256: str
    ordinal: int
    attempt: Attempt
    result_versions: tuple[str, ...]
    state: Literal["recorded-versions", "lineage-only", "no-local-result"]


class ProcessInput(Boundary):
    status: Literal["exited", "timeout", "output_limit"]
    exit_code: int | None
    seconds: float
    stdout: str = ""
    stderr: str = ""


class ProcessMeasurement(Record):
    status: str
    exit_code: int | None
    seconds: float
    output_bytes: int
    diagnostic_bytes: int


def _process(value: ProcessInput) -> ProcessMeasurement:
    return ProcessMeasurement(
        status=value.status,
        exit_code=value.exit_code,
        seconds=value.seconds,
        output_bytes=len(value.stdout.encode()),
        diagnostic_bytes=len(value.stderr.encode()),
    )


class GradeInput(Boundary):
    build: ProcessInput
    execution: ProcessInput | None = None
    cases: tuple[CaseResult, ...] = ()
    protocol_error: str | None = None


class GradeMeasurement(Record):
    build: ProcessMeasurement
    execution: ProcessMeasurement | None
    protocol_error_present: bool
    total_cases: int
    passed_cases: int
    source_correct: bool


def _grade(value: GradeInput) -> GradeMeasurement:
    correct = (
        value.build.exit_code == 0
        and value.execution is not None
        and value.execution.exit_code == 0
        and value.protocol_error is None
        and bool(value.cases)
        and all(c.passed for c in value.cases)
    )
    return GradeMeasurement(
        build=_process(value.build),
        execution=_process(value.execution) if value.execution else None,
        protocol_error_present=value.protocol_error is not None,
        total_cases=len(value.cases),
        passed_cases=sum(c.passed for c in value.cases),
        source_correct=correct,
    )


class AcceptedUsage(Boundary):
    input: int
    output: int
    cached_input: int | None = None
    cache_write_input: int | None = None
    reasoning_output: int | None = None


class TurnInput(Boundary):
    usage: AcceptedUsage | None = None
    model: str | None = None
    termination: str | None = None
    cumulative_tokens: int | None = None
    infrastructure_seconds: float | None = None


class TurnMeasurement(Record):
    owner: str
    ordinal: int
    usage: AcceptedUsage | None
    termination: str | None
    cumulative_tokens: int | None
    infrastructure_seconds: float | None


def _turn(owner: str, ordinal: int, value: TurnInput) -> TurnMeasurement:
    termination = (
        value.termination
        if value.termination
        in {
            "complete",
            "tool_use",
            "truncated",
            "refused",
            "provider_error",
            "unknown",
        }
        else None
    )
    return TurnMeasurement(
        owner=owner,
        ordinal=ordinal,
        usage=value.usage,
        termination=termination,
        cumulative_tokens=value.cumulative_tokens,
        infrastructure_seconds=value.infrastructure_seconds,
    )


class CheckInput(Boundary):
    after_turn: int
    source_sha256: str
    build: ProcessInput


class CheckMeasurement(Record):
    owner: str
    ordinal: int
    after_turn: int
    source_sha256: str
    build: ProcessMeasurement


class ResultInput(Boundary):
    schema_version: int = 1
    attempt: Attempt
    started_at: str
    image: str
    catalog_digest: str
    harness_digest: str
    prompt_digest: str
    source_digest: str | None
    status: Literal[
        "completed",
        "budget_exhausted",
        "refused",
        "truncated",
        "submission_error",
        "provider_error",
        "infrastructure_error",
    ]
    error: str | None = None
    turns: tuple[TurnInput, ...]
    tool_calls: int
    implementation_seconds: float
    infrastructure_seconds: float | None = None
    grade: GradeInput | None = None
    total_tokens: int | None
    cost_usd: Decimal | None
    known_tokens: int | None = None
    known_cost_usd: Decimal | None = None
    compilation_checks: tuple[CheckInput, ...] = ()


class AttemptMeasurement(Record):
    observation_id: str
    result_sha256: str
    source_aliases: tuple[str, ...]
    plan_sha256s: tuple[str, ...]
    attempt: Attempt
    started_at: str
    image: str
    catalog_digest: str
    harness_digest: str
    prompt_digest: str
    source_digest: str | None
    status: str
    error_present: bool
    accepted_turns: int
    tool_calls: int
    implementation_seconds: float
    infrastructure_seconds: float | None
    grade: GradeMeasurement | None
    total_tokens: int | None
    cost_usd: Decimal | None
    known_tokens: int | None
    known_cost_usd: Decimal | None


class CaseMeasurement(CaseResult):
    owner: str
    ordinal: int


class TokenDetails(Boundary):
    cached_tokens: int | None = None
    cache_write_tokens: int | None = None
    reasoning_tokens: int | None = None


class WireUsage(Boundary):
    input_tokens: int | None = None
    output_tokens: int | None = None
    total_tokens: int | None = None
    cache_read_input_tokens: int | None = None
    cache_creation_input_tokens: int | None = None
    cost: Decimal | None = None
    input_tokens_details: TokenDetails | None = None
    output_tokens_details: TokenDetails | None = None


class ResponseInput(Boundary):
    model: str | None = None
    status: str | None = None
    usage: WireUsage | None = None


class NativeMessage(Boundary):
    id: str | None = None
    model: str | None = None
    usage: WireUsage | None = None


class NativeModelUsage(Boundary):
    inputTokens: int | None = None
    outputTokens: int | None = None
    cacheReadInputTokens: int | None = None
    cacheCreationInputTokens: int | None = None
    thinkingTokens: int | None = None
    costUSD: Decimal | None = None
    contextWindow: int | None = None
    maxOutputTokens: int | None = None


class NativeEvent(Boundary):
    type: str
    message: NativeMessage | None = None
    usage: WireUsage | None = None
    total_cost_usd: Decimal | None = None
    is_error: bool | None = None
    num_turns: int | None = None
    duration_ms: float | None = None
    duration_api_ms: float | None = None
    ttft_ms: float | None = None
    modelUsage: dict[str, NativeModelUsage] | None = None


class RecoveryInput(Boundary):
    attempt: int | None = None
    delay_seconds: float | None = None
    request_seconds: float | None = None


class RequestInput(Boundary):
    model: str | None = None


class TransportFailure(StrEnum):
    CONNECT_TIMEOUT = "ConnectTimeout"
    READ_TIMEOUT = "ReadTimeout"
    WRITE_TIMEOUT = "WriteTimeout"
    POOL_TIMEOUT = "PoolTimeout"
    TIMEOUT = "TimeoutException"
    CONNECT = "ConnectError"
    READ = "ReadError"
    WRITE = "WriteError"
    CLOSE = "CloseError"
    NETWORK = "NetworkError"
    REMOTE_PROTOCOL = "RemoteProtocolError"
    LOCAL_PROTOCOL = "LocalProtocolError"
    PROTOCOL = "ProtocolError"
    PROXY = "ProxyError"
    UNSUPPORTED_PROTOCOL = "UnsupportedProtocol"
    TRANSPORT = "TransportError"
    HTTP = "HTTPError"
    OTHER = "other"


def _transport(value: str | None) -> TransportFailure | None:
    if value is None:
        return None
    try:
        return TransportFailure(value)
    except ValueError:
        return TransportFailure.OTHER


class WireFrame(Boundary):
    request: RequestInput | str | None = None
    response: ResponseInput | None = None
    status_code: int | None = None
    transport_error: str | None = None
    route_wait_seconds: float | None = None
    retry_after_seconds: float | None = None
    recovery: RecoveryInput | None = None
    output_token_cap: int | None = None
    exit_code: int | None = None
    events: tuple[NativeEvent, ...] = ()


class RequestMeasurement(Record):
    owner: str
    trace_sha256: str
    ordinal: int
    request_sha256: str
    transport: Literal["api", "native-cli", "codex-turn"]
    requested_model: str | None
    reported_model: str | None
    response_status: str | None
    status_code: int | None
    transport_error_present: bool
    transport_error_kind: TransportFailure | None
    route_wait_seconds: float | None
    retry_after_seconds: float | None
    recovery: RecoveryInput | None
    usage: WireUsage | None
    output_token_cap: int | None
    process_exit_code: int | None


class TraceMeasurement(Record):
    owner: str
    source: FileDigest


class NativeMeasurement(Record):
    owner: str
    trace_sha256: str
    request_ordinal: int
    event_ordinal: int
    layer: Literal["assistant", "result"]
    message_id_sha256: str | None
    reported_model: str | None
    usage: WireUsage | None
    cli_estimated_usd: Decimal | None
    is_error: bool | None
    num_turns: int | None
    duration_ms: float | None
    duration_api_ms: float | None
    ttft_ms: float | None
    model_usage: dict[str, NativeModelUsage] | None


class NativeProcessMeasurement(Record):
    source: FileDigest
    process: ProcessMeasurement


class SavedGradeMeasurement(Record):
    owner: str
    source: FileDigest
    attempt_id: str | None
    kind: Literal["public-revision", "saved-grade"]
    grade: GradeMeasurement


class SavedProcessMeasurement(Record):
    source: FileDigest
    attempt_id: str | None
    process: ProcessMeasurement


class PendingInput(Boundary):
    attempt: Attempt
    started_at: str
    implementation_seconds: float
    infrastructure_seconds: float | None = None
    catalog_digest: str | None = None
    harness_digest: str | None = None


class PendingMeasurement(PendingInput):
    source: FileDigest


class ReviewInput(Boundary):
    requirement: str
    verdict: Literal["met", "partial", "missing", "uncertain"]


class AssessmentInput(Boundary):
    requirements: tuple[ReviewInput, ...] = ()
    limitations: tuple[str, ...] = ()
    contradicts_executable_grade: bool


class JudgeInput(Boundary):
    config: ModelConfig
    status: Literal["assessed", "invalid_assessment", "provider_error"]
    assessment: AssessmentInput | None = None
    turn: TurnInput | None = None
    cost_usd: Decimal | None = None


class JudgeMeasurement(Record):
    source: FileDigest
    model: SafeModel
    status: str
    requirements: tuple[ReviewInput, ...]
    limitations_count: int | None
    contradicts_executable_grade: bool | None
    cost_usd: Decimal | None


class CountMeasurement(Boundary):
    passed: int
    total: int


class AccountingMeasurement(Boundary):
    trace_available: bool | None = None
    requests: int | None = None
    known_tokens_lower_bound: int | None = None
    unavailable_token_requests: int | None = None
    reported_charge_subtotal: Decimal | None = None
    unavailable_request_charges: int | None = None
    accepted_requests: int | None = None
    reported_model_messages: int | None = None
    unavailable_message_id_requests: int | None = None
    known_tokens: int | None = None
    input_tokens: int | None = None
    output_tokens: int | None = None
    cached_input_tokens: int | None = None
    cache_write_tokens: int | None = None
    unavailable_usage_requests: int | None = None
    cli_estimated_usd: Decimal | None = None
    unavailable_estimate_requests: int | None = None
    billed_usd: Decimal | None = None


class ProjectionInput(Boundary):
    id: str
    arm: str | None = None
    plan_slot_id: str | None = None
    source_epoch: str | None = None
    diagnostic_parent_id: str | None = None
    model: str | None = None
    task: str | None = None
    language: str | None = None
    domain: str | None = None
    representation: str | None = None
    repetition: int | None = None
    feedback: str | None = None
    recorded: bool
    graded: bool
    status: str
    source_correct: bool | None = None
    normal_correct: bool | None = None
    program_outcome: str | None = None
    result_sha256: str | None = None
    source_sha256: str | None = None
    pending_state_sha256: str | None = None
    source_harness_digest: str | None = None
    supplemental_grade_sha256: str | None = None
    compilation_checks: int | None = None
    failed_compilation_checks: int | None = None
    final_source_compiled: bool | None = None
    final_revision_compiled: bool | None = None
    last_compilation_passed: bool | None = None
    feature_checks: CountMeasurement | None = None
    regression_checks: CountMeasurement | None = None
    implementation_seconds: float | None = None
    infrastructure_seconds: float | None = None
    accounting: AccountingMeasurement | None = None
    api_accounting: AccountingMeasurement | None = None
    cli_accounting: AccountingMeasurement | None = None


class ProjectionMeasurement(Record):
    source: FileDigest
    ordinal: int
    measurement: ProjectionInput


class LineageMeasurement(Record):
    source: FileDigest
    pointer: str
    role: str
    child_attempt_id: str | None
    parent_attempt_id: str | None
    logical_slot_id: str | None
    observation_id: str | None
    source_epoch: str | None
    result_sha256: str | None
    source_plan_sha256: str | None
    source_harness_digest: str | None
    trace_prefix_requests: int | None


def _text(value: ExactJson) -> str | None:
    return value if isinstance(value, str) else None


def _lineages(
    value: ExactJson, source: FileDigest, pointer: str = ""
) -> Iterator[LineageMeasurement]:
    if isinstance(value, list):
        for i, child in enumerate(value):
            yield from _lineages(child, source, f"{pointer}/{i}")
    elif isinstance(value, dict):
        child_id = _text(value.get("child_attempt_id")) or _text(value.get("child_slot_id"))
        if child_id is not None:
            result = value.get("result")
            result_sha = _text(value.get("result_sha256"))
            if isinstance(result, dict):
                result_sha = _text(result.get("sha256")) or result_sha
            n = value.get("trace_prefix_requests")
            yield LineageMeasurement(
                source=source,
                pointer=pointer,
                role=_text(value.get("kind")) or _text(value.get("role")) or pointer.split("/")[-2],
                child_attempt_id=child_id,
                parent_attempt_id=_text(value.get("parent_attempt_id")),
                logical_slot_id=_text(value.get("logical_slot_id")),
                observation_id=_text(value.get("observation_id")) or _text(value.get("row_id")),
                source_epoch=_text(value.get("source_epoch")),
                result_sha256=result_sha,
                source_plan_sha256=_text(value.get("source_plan_sha256")),
                source_harness_digest=_text(value.get("source_harness_digest")),
                trace_prefix_requests=n if type(n) is int else None,
            )
        for key, child in value.items():
            if isinstance(child, (dict, list)):
                yield from _lineages(child, source, f"{pointer}/{key}")


class _Inputs:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.files: dict[str, FileDigest] = {}

    def read(self, path: Path) -> tuple[bytes, FileDigest]:
        raw = path.read_bytes()
        name = path.relative_to(self.root).as_posix()
        item = FileDigest(path=name, sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw))
        if name in self.files and self.files[name] != item:
            raise ValueError(f"Evidence changed during export: {name}")
        self.files[name] = item
        return raw, item


class _Tables:
    """Own deterministic byte-bounded shard writes; callers only emit domain rows."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.rows: Counter[str] = Counter()
        self.parts: dict[str, list[bytearray]] = defaultdict(list)

    def emit(self, table: Table, row: BaseModel) -> None:
        raw = (
            json.dumps(
                row.model_dump(mode="python"),
                default=_decimal_json,
                ensure_ascii=False,
                allow_nan=False,
                separators=(",", ":"),
            ).encode()
            + b"\n"
        )
        parts = self.parts[table]
        if not parts or len(parts[-1]) + len(raw) > SHARD_BYTES:
            parts.append(bytearray())
        parts[-1].extend(raw)
        self.rows[table] += 1

    def finish(self) -> tuple[Shard, ...]:
        result = []
        for name, parts in sorted(self.parts.items()):
            for index, raw in enumerate(parts):
                path = f"{name}-{index:05}.jsonl"
                (self.root / path).write_bytes(raw)
                result.append(
                    Shard(
                        table=name,
                        path=path,
                        bytes=len(raw),
                        sha256=hashlib.sha256(raw).hexdigest(),
                        rows=raw.count(b"\n"),
                    )
                )
        return tuple(result)


def _decimal_json(value: object) -> str:
    if isinstance(value, Decimal):
        return format(value, "f")
    raise TypeError(f"Unsupported measurement value: {type(value).__name__}")


def _paths(source: Path) -> tuple[Path, ...]:
    excluded = {"__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache"}
    found: list[Path] = []
    for root, dirs, files in os.walk(source):
        dirs[:] = [d for d in dirs if d not in excluded]
        found.extend(Path(root) / name for name in files if name.endswith(".json"))
    return tuple(sorted(found))


def _wire(
    owner: str, complete: ExactJson, origin: FileDigest, tables: _Tables, models: frozenset[str]
) -> None:
    if not isinstance(complete, list):
        raise ValueError("A saved provider trace must be an array")
    frames = TypeAdapter(tuple[WireFrame, ...]).validate_python(complete)
    tables.emit("trace-snapshots", TraceMeasurement(owner=owner, source=origin))
    for index, frame in enumerate(frames):
        if frame.request is None:
            continue
        original = complete[index]
        assert isinstance(original, dict)
        request_sha = hashlib.sha256(
            json.dumps(original["request"], sort_keys=True, default=float).encode()
        ).hexdigest()
        response = frame.response
        requested = frame.request.model if isinstance(frame.request, RequestInput) else None
        kind: Literal["api", "native-cli", "codex-turn"] = (
            "native-cli" if isinstance(frame.request, str) else "api" if requested else "codex-turn"
        )
        status = response.status if response else None
        tables.emit(
            "requests",
            RequestMeasurement(
                owner=owner,
                trace_sha256=origin.sha256,
                ordinal=index,
                request_sha256=request_sha,
                transport=kind,
                requested_model=requested if requested in models else None,
                reported_model=response.model if response and response.model in models else None,
                response_status=status
                if status in {"completed", "incomplete", "failed", "queued", "in_progress"}
                else None,
                status_code=frame.status_code,
                transport_error_present=frame.transport_error is not None,
                transport_error_kind=_transport(frame.transport_error),
                route_wait_seconds=frame.route_wait_seconds,
                retry_after_seconds=frame.retry_after_seconds,
                recovery=frame.recovery,
                usage=response.usage if response else None,
                output_token_cap=frame.output_token_cap,
                process_exit_code=frame.exit_code,
            ),
        )
        for j, event in enumerate(frame.events):
            if event.type not in ("assistant", "result"):
                continue
            message = event.message
            tables.emit(
                "native-events",
                NativeMeasurement(
                    owner=owner,
                    trace_sha256=origin.sha256,
                    request_ordinal=index,
                    event_ordinal=j,
                    layer="assistant" if event.type == "assistant" else "result",
                    message_id_sha256=hashlib.sha256(message.id.encode()).hexdigest()
                    if message and message.id
                    else None,
                    reported_model=message.model if message and message.model in models else None,
                    usage=message.usage if message else event.usage,
                    cli_estimated_usd=event.total_cost_usd,
                    is_error=event.is_error,
                    num_turns=event.num_turns,
                    duration_ms=event.duration_ms,
                    duration_api_ms=event.duration_api_ms,
                    ttft_ms=event.ttft_ms,
                    model_usage={
                        label
                        if label in models
                        else f"sha256:{hashlib.sha256(label.encode()).hexdigest()}": measured
                        for label, measured in event.modelUsage.items()
                    }
                    if event.modelUsage is not None
                    else None,
                ),
            )


def export_dataset(source: Path, output: Path) -> DatasetManifest:
    """Export all recognized saved measurements; never execute or mutate an experiment."""
    source, output = source.resolve(), output.resolve()
    if output.exists():
        raise FileExistsError(output)
    if not source.is_dir():
        raise NotADirectoryError(source)
    paths = _paths(source)
    inputs = _Inputs(source)
    plans: dict[str, tuple[Plan, list[str]]] = {}
    observed: dict[str, tuple[ResultInput, list[Path]]] = {}
    native: list[tuple[FileDigest, ProcessInput]] = []
    lineages: list[LineageMeasurement] = []
    for path in paths:
        if path.name == "result.json":
            raw, origin = inputs.read(path)
            value = _json(raw)
            if isinstance(value, dict) and "attempt" in value:
                result = ResultInput.model_validate(value)
                owner = f"{result.attempt.id}:{origin.sha256}"
                if owner in observed:
                    observed[owner][1].append(path)
                else:
                    observed[owner] = result, [path]
            else:
                native.append((origin, ProcessInput.model_validate(value)))
        elif "plan" in path.name:
            raw, origin = inputs.read(path)
            value = _json(raw)
            if isinstance(value, dict) and all(
                k in value for k in ("config", "attempts", "harness_digest", "catalog_digest")
            ):
                plan = Plan.model_validate(value)
                if origin.sha256 in plans:
                    plans[origin.sha256][1].append(origin.path)
                else:
                    plans[origin.sha256] = plan, [origin.path]
        elif path.name in ("continuation.json", "lineage.json", "source-lineage.json"):
            raw, origin = inputs.read(path)
            lineages.extend(_lineages(_json(raw), origin))
    models = frozenset(m.model for plan, _ in plans.values() for m in plan.config.models.values())
    versions: dict[str, list[str]] = defaultdict(list)
    for owner, (result, _) in observed.items():
        versions[result.attempt.id].append(owner)
    linked = {x.child_attempt_id for x in lineages}
    membership: dict[str, list[str]] = defaultdict(list)
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".langbench-dataset-", dir=output.parent) as temporary:
        staging = Path(temporary)
        tables = _Tables(staging)
        for digest, (plan, aliases) in sorted(plans.items()):
            c = plan.config
            tables.emit(
                "plans",
                PlanMeasurement(
                    plan_sha256=digest,
                    source_aliases=tuple(sorted(aliases)),
                    image=plan.image,
                    catalog_digest=plan.catalog_digest,
                    harness_digest=plan.harness_digest,
                    config=Configuration(
                        name=c.name,
                        interaction=c.interaction,
                        completion=c.completion,
                        models={name: _model(m) for name, m in c.models.items()},
                        repetitions=c.repetitions,
                        parallelism=c.parallelism,
                        seed=c.seed,
                        variants=c.variants,
                        budget=c.budget,
                    ),
                ),
            )
            for i, attempt in enumerate(plan.attempts):
                membership[attempt.id].append(digest)
                tables.emit(
                    "slots",
                    SlotMeasurement(
                        plan_sha256=digest,
                        ordinal=i,
                        attempt=attempt,
                        result_versions=tuple(sorted(versions.get(attempt.id, []))),
                        state="recorded-versions"
                        if attempt.id in versions
                        else "lineage-only"
                        if attempt.id in linked
                        else "no-local-result",
                    ),
                )
        processed_traces: set[tuple[str, str]] = set()
        processed_trace_paths: set[Path] = set()
        for owner, (r, result_aliases) in sorted(observed.items()):
            tables.emit(
                "attempts",
                AttemptMeasurement(
                    observation_id=owner,
                    result_sha256=owner.split(":", 1)[1],
                    source_aliases=tuple(
                        sorted(p.relative_to(source).as_posix() for p in result_aliases)
                    ),
                    plan_sha256s=tuple(sorted(membership[r.attempt.id])),
                    attempt=r.attempt,
                    started_at=r.started_at,
                    image=r.image,
                    catalog_digest=r.catalog_digest,
                    harness_digest=r.harness_digest,
                    prompt_digest=r.prompt_digest,
                    source_digest=r.source_digest,
                    status=r.status,
                    error_present=r.error is not None,
                    accepted_turns=len(r.turns),
                    tool_calls=r.tool_calls,
                    implementation_seconds=r.implementation_seconds,
                    infrastructure_seconds=r.infrastructure_seconds,
                    grade=_grade(r.grade) if r.grade else None,
                    total_tokens=r.total_tokens,
                    cost_usd=r.cost_usd,
                    known_tokens=r.known_tokens,
                    known_cost_usd=r.known_cost_usd,
                ),
            )
            for i, turn in enumerate(r.turns):
                tables.emit("turns", _turn(owner, i, turn))
            if r.grade:
                for i, case in enumerate(r.grade.cases):
                    tables.emit(
                        "cases", CaseMeasurement(owner=owner, ordinal=i, **case.model_dump())
                    )
            for i, check in enumerate(r.compilation_checks):
                tables.emit(
                    "checks",
                    CheckMeasurement(
                        owner=owner,
                        ordinal=i,
                        after_turn=check.after_turn,
                        source_sha256=check.source_sha256,
                        build=_process(check.build),
                    ),
                )
            for alias in result_aliases:
                trace = alias.with_name("provider.json")
                if trace.is_file():
                    raw, origin = inputs.read(trace)
                    processed_trace_paths.add(trace)
                    if (owner, origin.sha256) not in processed_traces:
                        _wire(owner, _json(raw), origin, tables, models)
                        processed_traces.add((owner, origin.sha256))
        for origin, process_value in native:
            tables.emit(
                "native-processes",
                NativeProcessMeasurement(source=origin, process=_process(process_value)),
            )
        for item in lineages:
            tables.emit("lineage", item)
        for path in paths:
            if path.name == "run.json":
                raw, origin = inputs.read(path)
                value = _json(raw)
                if not isinstance(value, dict) or not all(
                    key in value for key in ("run_id", "recipe", "publication")
                ):
                    continue
                header = RunInput.model_validate(value)
                tables.emit(
                    "runs",
                    RunMeasurement(
                        source=origin,
                        run_id=header.run_id,
                        recipe=header.recipe,
                        publication=header.publication,
                        started_at=header.started_at,
                        catalog_name=Path(header.catalog).name,
                        image=header.image,
                        workers=header.workers,
                        subscription_runtime=header.subscription_runtime,
                        arms=header.arms,
                        historical_instruments={
                            k: _model(v) for k, v in header.historical_instruments.items()
                        },
                        api_spend_limit=header.api_spend_limit,
                        runner_sha256=header.runner_sha256,
                    ),
                )
            elif path.name == "closure.json" or path.name.endswith("-closed.json"):
                raw, origin = inputs.read(path)
                value = _json(raw)
                if isinstance(value, dict) and all(
                    k in value for k in ("scheduled", "recorded", "pending")
                ):
                    closed = ClosureInput.model_validate(value)
                    tables.emit(
                        "closures", ClosureMeasurement(source=origin, **closed.model_dump())
                    )
            elif path.name in ("public-grade.json", "grade.json"):
                raw, origin = inputs.read(path)
                measured_grade = GradeInput.model_validate(_json(raw))
                owner = f"grade-snapshot:{origin.path}:{origin.sha256}"
                tables.emit(
                    "saved-grades",
                    SavedGradeMeasurement(
                        owner=owner,
                        source=origin,
                        attempt_id=next((p for p in path.parts if p in membership), None),
                        kind="public-revision"
                        if path.name == "public-grade.json"
                        else "saved-grade",
                        grade=_grade(measured_grade),
                    ),
                )
                for index, case in enumerate(measured_grade.cases):
                    tables.emit(
                        "cases", CaseMeasurement(owner=owner, ordinal=index, **case.model_dump())
                    )
            elif path.name == "build.json":
                raw, origin = inputs.read(path)
                measured_process = ProcessInput.model_validate(_json(raw))
                tables.emit(
                    "saved-processes",
                    SavedProcessMeasurement(
                        source=origin,
                        attempt_id=next((p for p in path.parts if p in membership), None),
                        process=_process(measured_process),
                    ),
                )
            elif path.name == "provider.json" and path not in processed_trace_paths:
                raw, origin = inputs.read(path)
                checkpoint = path.with_name("pending-state.json")
                owner = f"trace-only:{origin.path}:{origin.sha256}"
                if checkpoint.is_file():
                    checkpoint_raw, checkpoint_origin = inputs.read(checkpoint)
                    pending = PendingInput.model_validate(_json(checkpoint_raw))
                    owner = f"pending:{pending.attempt.id}:{checkpoint_origin.sha256}"
                _wire(owner, _json(raw), origin, tables, models)
            elif path.name == "pending-state.json":
                raw, origin = inputs.read(path)
                pending = PendingInput.model_validate(_json(raw))
                tables.emit("pending", PendingMeasurement(source=origin, **pending.model_dump()))
            elif "assessments" in path.parts and path.suffix == ".json":
                raw, origin = inputs.read(path)
                value = _json(raw)
                if not isinstance(value, dict) or not all(
                    k in value for k in ("config", "status", "assessment", "turn")
                ):
                    continue
                judge = JudgeInput.model_validate(value)
                a = judge.assessment
                tables.emit(
                    "judges",
                    JudgeMeasurement(
                        source=origin,
                        model=_model(judge.config),
                        status=judge.status,
                        requirements=a.requirements if a else (),
                        limitations_count=len(a.limitations) if a else None,
                        contradicts_executable_grade=a.contradicts_executable_grade if a else None,
                        cost_usd=judge.cost_usd,
                    ),
                )
                if judge.turn:
                    tables.emit("turns", _turn(f"judge:{origin.sha256}", 0, judge.turn))
                embedded = value.get("trace")
                if isinstance(embedded, list) and embedded:
                    _wire(f"judge:{origin.sha256}", embedded, origin, tables, models)
            elif path.name == "attempts.json":
                raw, origin = inputs.read(path)
                value = _json(raw)
                if not isinstance(value, list):
                    continue
                for i, row in enumerate(value):
                    if not isinstance(row, dict):
                        continue
                    inner = row.get("row", row)
                    if not isinstance(inner, dict) or not all(
                        k in inner for k in ("id", "recorded", "graded", "status")
                    ):
                        continue
                    projected = ProjectionInput.model_validate(inner)
                    if "row" in row:
                        projected = projected.model_copy(
                            update={
                                k: row[k]
                                for k in ("arm", "plan_slot_id", "source_epoch")
                                if k in row
                            }
                        )
                    tables.emit(
                        "projections",
                        ProjectionMeasurement(source=origin, ordinal=i, measurement=projected),
                    )
        for source_file in sorted(inputs.files.values(), key=lambda p: p.path):
            tables.emit("sources", source_file)
        shards = tables.finish()
        schema_types: dict[str, type[BaseModel]] = {
            "plans": PlanMeasurement,
            "slots": SlotMeasurement,
            "attempts": AttemptMeasurement,
            "turns": TurnMeasurement,
            "cases": CaseMeasurement,
            "checks": CheckMeasurement,
            "requests": RequestMeasurement,
            "native-events": NativeMeasurement,
            "native-processes": NativeProcessMeasurement,
            "pending": PendingMeasurement,
            "judges": JudgeMeasurement,
            "projections": ProjectionMeasurement,
            "lineage": LineageMeasurement,
            "sources": FileDigest,
            "trace-snapshots": TraceMeasurement,
            "saved-grades": SavedGradeMeasurement,
            "saved-processes": SavedProcessMeasurement,
            "runs": RunMeasurement,
            "closures": ClosureMeasurement,
        }
        schema = {name: model.model_json_schema() for name, model in schema_types.items()}
        schema_raw = (json.dumps(schema, sort_keys=True, indent=2) + "\n").encode()
        (staging / "schema.json").write_bytes(schema_raw)
        manifest = DatasetManifest(
            source_directory_name=source.name,
            counts=DatasetCounts(
                attempt_versions=len(observed),
                attempt_ids=len(versions),
                physical_attempt_files=sum(len(v[1]) for v in observed.values()),
                plans=len(plans),
                planned_slots=tables.rows["slots"],
                unique_planned_ids=len(membership),
                native_processes=len(native),
                pending_snapshots=tables.rows["pending"],
                judges=tables.rows["judges"],
                unmapped_attempt_versions=sum(
                    r.attempt.id not in membership for r, _ in observed.values()
                ),
            ),
            table_rows=dict(sorted(tables.rows.items())),
            files=(
                *shards,
                Shard(
                    table="schema",
                    path="schema.json",
                    bytes=len(schema_raw),
                    sha256=hashlib.sha256(schema_raw).hexdigest(),
                    rows=1,
                ),
            ),
            disclosures=(
                "Measurement-only projection: solver programs, prompts, reasoning, tool arguments/"
                "results, process stdout/stderr, raw errors, credentials and archives "
                "are excluded.",
                "Original result-byte hashes distinguish revisions sharing an attempt ID; aliases "
                "retain identical copies. Original local source files are not needed to read or "
                "verify this dataset.",
                "No-local-result slots are not automatically pending: retained/continued logical "
                "populations must use lineage and the separately preserved published projections.",
                "API wire, accepted-turn, native assistant and native final-result usage are "
                "distinct layers. Do not sum layers, historical snapshots or continued prefixes. "
                "Native price estimates do not establish billed USD.",
                "Missing values remain null. Historical projections retain their own populations "
                "and accounting definitions. Export invokes no models/programs/graders/Nexus.",
            ),
        )
        (staging / "manifest.json").write_text(manifest.model_dump_json(indent=2) + "\n")
        for relative_name, before in inputs.files.items():
            if hashlib.sha256((source / relative_name).read_bytes()).hexdigest() != before.sha256:
                raise ValueError(f"Evidence changed during export: {relative_name}")
        if output.exists():
            raise FileExistsError(output)
        staging.rename(output)
    return manifest


def verify_dataset(output: Path) -> DatasetManifest:
    """Verify the committed dataset alone, without original run files or a service."""
    output = output.resolve()
    manifest = DatasetManifest.model_validate_json((output / "manifest.json").read_bytes())
    expected = {item.path for item in manifest.files}
    if len(expected) != len(manifest.files) or expected | {"manifest.json"} != {
        p.name for p in output.iterdir()
    }:
        raise ValueError("Dataset file inventory changed")
    observed: Counter[str] = Counter()
    for item in manifest.files:
        name = Path(item.path)
        if name.is_absolute() or len(name.parts) != 1 or name.name in ("", ".", ".."):
            raise ValueError("Unsafe dataset shard path")
        path = output / name
        if path.is_symlink() or not path.is_file():
            raise ValueError("Dataset shard changed")
        raw = path.read_bytes()
        rows = raw.count(b"\n") if name.suffix == ".jsonl" else 1
        if (
            len(raw) != item.bytes
            or hashlib.sha256(raw).hexdigest() != item.sha256
            or rows != item.rows
        ):
            raise ValueError(f"Dataset shard changed: {name.name}")
        if name.suffix == ".jsonl":
            observed[item.table] += rows
    if dict(observed) != manifest.table_rows:
        raise ValueError("Dataset row counts changed")
    return manifest
