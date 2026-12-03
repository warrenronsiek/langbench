# @feature experiments
# @spec docs/features/experiments.md
# @entrypoint load_native_restoration
# @entrypoint create_native_session
# @boundary One pinned interrupted CLI transcript may resume through the unchanged native adapter.
"""Operational repair for the single allowlisted sleep interruption; never launch on import."""

import hashlib
import json
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

import httpx
from pydantic import BaseModel, JsonValue, TypeAdapter, ValidationError

from langbench.catalog.store import Catalog
from langbench.experiments.plan import Plan, validate_plan
from langbench.experiments.restoration import (
    AttemptRestoration,
    RestorationFile,
    RestoredFile,
    SavedTool,
)
from langbench.experiments.runner import AttemptResult
from langbench.providers import claude_cli as frozen
from langbench.providers.api import (
    ModelConfig,
    ProviderError,
    ProviderResumeState,
    Purpose,
    ToolResult,
    Turn,
)
from langbench.providers.claude_cli import ClaudeCliSession, _Message, _Result
from langbench.providers.recovery import ProviderBlocked, ProviderDeadline

ATTEMPT_ID = "666dd323fd320bfd7f4a"
ORIGINAL_RUN = "langbench-229853d543e54a28e795a506-run"
BASE_CLI_SHA256 = "cff9d07f790e240e89e17573b117ef8d53f592a8edb9776967e03ca7ffc22e59"
PLAN_SHA256 = "58bd345666970c5c0cfc5b5f38856433a7e5901406838348d0969a1cc404d2ad"
RESULT_SHA256 = "58b2cdba6bc66094cbe3a2d86c5346a52b61326f21a8fec6d5aee5bf55e67947"
TRACE_SHA256 = "044d839c7fe68d6f31547ba82223bd3fd1af6e43c6df9be48007d9dda1eb0624"
TOOLS_SHA256 = "bade5fba39e85945df79c7da52b003be1948492a538a2d77f78f8ded2eb72217"
CONFIG_SHA256 = "965837adb1809f2112bf10632acfc8f88186d66ff0ef93fd075cb9fbdd3ea6b5"
STATE_SHA256 = "9d8171f97536572a277601b03c350d8b30caa7bc685b1523dca5c3f2ced10955"
SLEEP_TEXT = (
    "API Error: Your computer went to sleep mid-response. The response above may be incomplete."
)
WIRE_BUDGET = 24000


def digest(value: JsonValue) -> str:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    ).hexdigest()


class Exchange(BaseModel):
    request: str
    events: list[dict[str, JsonValue]] = []
    exit_code: int | None = None


def wire_tokens(trace: list[JsonValue] | tuple[JsonValue, ...]) -> int:
    total = 0
    for raw in trace:
        try:
            exchange = Exchange.model_validate(raw)
        except ValidationError:
            raise ProviderBlocked(
                "Native recovery has invalid wire evidence; checkpoint required"
            ) from None
        replies = [e for e in exchange.events if e.get("type") == "result"]
        if len(replies) != 1:
            raise ProviderBlocked("Native recovery has unavailable wire usage; checkpoint required")
        try:
            usage = _Result.model_validate(replies[0]).usage
        except ValidationError:
            raise ProviderBlocked(
                "Native recovery has invalid wire usage; checkpoint required"
            ) from None
        if usage is None:
            raise ProviderBlocked("Native recovery has unavailable wire usage; checkpoint required")
        total += (
            usage.input_tokens
            + usage.cache_read_input_tokens
            + usage.cache_creation_input_tokens
            + usage.output_tokens
        )
    return total


def verified_sleep(exchange: Exchange, config: ModelConfig) -> bool:
    synthetic = []
    for event in exchange.events:
        message = event.get("message")
        if (
            event.get("type") == "assistant"
            and isinstance(message, dict)
            and message.get("model") == "<synthetic>"
        ):
            synthetic.append(event)
    if len(synthetic) != 1 or synthetic[0].get("error") != "server_error":
        return False
    message = synthetic[0]["message"]
    if not isinstance(message, dict) or message.get("content") != [
        {"type": "text", "text": SLEEP_TEXT}
    ]:
        return False
    initialized = [
        e for e in exchange.events if e.get("type") == "system" and e.get("subtype") == "init"
    ]
    if (
        len(initialized) != 1
        or config.claude_cli is None
        or initialized[0].get("claude_code_version") != config.claude_cli.version
        or initialized[0].get("additional_directories") != []
    ):
        return False
    replies = [e for e in exchange.events if e.get("type") == "result"]
    if len(replies) != 1:
        return False
    try:
        if not _Result.model_validate(replies[0]).is_error:
            return False
        # Removing only the exact operational sentinel must restore ordinary frozen validation.
        # The returned action is never accepted or executed: the entire request is retried.
        ClaudeCliSession.decode_turn(
            [e for e in exchange.events if e is not synthetic[0]],
            config.model,
            exchange.exit_code or 0,
        )
    except (ProviderError, ValidationError):
        return False
    return True


class NativeContinuation:
    def __init__(
        self, config: ModelConfig, purpose: Purpose, state: ProviderResumeState, trace_path: Path
    ) -> None:
        if hashlib.sha256(Path(frozen.__file__).read_bytes()).hexdigest() != BASE_CLI_SHA256:
            raise ProviderError("Frozen native adapter source changed")
        if (
            purpose != Purpose.EDIT_WORKSPACE
            or digest(config.model_dump(mode="json")) != CONFIG_SHA256
            or digest(state.model_dump(mode="json")) != STATE_SHA256
        ):
            raise ProviderError("Native recovery differs from the one approved interrupted case")
        if trace_path.exists():
            raise ProviderError("Native recovery trace destination must be new")
        trace = deepcopy(list(state.trace))
        if len(trace) != 2 or not verified_sleep(Exchange.model_validate(trace[-1]), config):
            raise ProviderError("Approved native sleep interruption is not recoverable")
        if wire_tokens(trace) != 4275:
            raise ProviderError("Approved native prefix accounting changed")
        self._cli = ClaudeCliSession(config, purpose, trace_path=trace_path)
        self._cli._messages = TypeAdapter(list[_Message]).validate_python(
            deepcopy(state.request.get("messages"))
        )
        self._cli.trace = trace
        self.trace = self._cli.trace
        self._config = config
        self._trace_path = trace_path
        self._ready_request: dict[str, JsonValue] | None = deepcopy(state.request)
        self._persist()

    def _persist(self) -> None:
        self._trace_path.write_text(json.dumps(self.trace, indent=2) + "\n")

    def turn(
        self, prompt: str, results: tuple[ToolResult, ...], max_output: int | None, timeout: float
    ) -> Turn:
        if self._ready_request is not None:
            if prompt or results or {"messages": self._cli._messages} != self._ready_request:
                raise ProviderError("Native recovery ready request changed")
            self._ready_request = None
        if max_output is None:
            raise ProviderError("Native recovery requires an explicit output cap")
        deadline = monotonic() + timeout
        delay = 1.0
        while True:
            consumed = wire_tokens(self.trace)
            if consumed >= WIRE_BUDGET:
                raise ProviderDeadline("Native recovery wire token budget exhausted")
            remaining = deadline - monotonic()
            if remaining <= 0:
                raise ProviderDeadline("Native recovery remaining active time exhausted")
            cap = min(max_output, WIRE_BUDGET - consumed)
            before = len(self.trace)
            try:
                turn = self._cli.turn(prompt, results, cap, remaining)
            except ProviderError:
                retry = False
                if len(self.trace) > before:
                    try:
                        retry = verified_sleep(
                            Exchange.model_validate(self.trace[-1]), self._config
                        )
                    except ValidationError:
                        pass
                if not retry:
                    self._persist()
                    raise
                consumed = wire_tokens(self.trace)
                remaining = deadline - monotonic()
                if consumed >= WIRE_BUDGET or remaining <= 0:
                    raise ProviderDeadline(
                        "Native recovery retry has no remaining budget"
                    ) from None
                wait = min(delay, remaining)
                raw = self.trace[-1]
                assert isinstance(raw, dict)
                raw["recovery"] = {
                    "action": "retry",
                    "reason": "verified-native-sleep",
                    "delay_seconds": wait,
                    "known_wire_tokens": consumed,
                }
                self._persist()
                if self._cli._cancelled.wait(wait):
                    raise ProviderBlocked("Native recovery cancelled") from None
                prompt, results = "", ()
                delay = min(delay * 2, 30)
                continue
            self._persist()
            return turn.model_copy(update={"cumulative_tokens": wire_tokens(self.trace)})

    def close(self) -> None:
        self._cli.close()


class NativeRestoration(AttemptRestoration):
    parent_nexus_run_id: str
    parent_result_sha256: str
    known_wire_tokens: int
    native_adapter_source_sha256: str

    def receipt(self, plan: Plan, started_at: str) -> dict[str, JsonValue]:
        return {
            **super().receipt(plan, started_at),
            "parent_nexus_run_id": self.parent_nexus_run_id,
            "parent_result_sha256": self.parent_result_sha256,
            "known_wire_tokens_including_unaccepted": self.known_wire_tokens,
            "native_adapter_source_sha256": self.native_adapter_source_sha256,
            "sidecar_source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "operational_repair": "single-allowlisted-native-sleep-interruption",
        }


def load_native_restoration(
    plan_path: Path, original: Path, catalog_path: Path
) -> NativeRestoration:
    plan_raw = plan_path.read_bytes()
    if hashlib.sha256(plan_raw).hexdigest() != PLAN_SHA256:
        raise ValueError("Native operational repair requires the exact original plan")
    evidence = []
    raw = {}
    for name, expected in (
        ("result.json", RESULT_SHA256),
        ("provider.json", TRACE_SHA256),
        ("tools.json", TOOLS_SHA256),
        ("nexus-record.json", None),
    ):
        path = original / name
        if path.is_symlink():
            raise ValueError("Original native repair evidence must be regular files")
        content = path.read_bytes()
        hashed = hashlib.sha256(content).hexdigest()
        if expected is not None and hashed != expected:
            raise ValueError("Original native repair evidence changed")
        raw[name] = content
        evidence.append(RestorationFile(path=name, sha256=hashed, bytes=len(content)))
    if json.loads(raw["nexus-record.json"]) != {"run_id": ORIGINAL_RUN}:
        raise ValueError("Original native archived run differs")
    plan = Plan.model_validate_json(plan_raw)
    catalog = Catalog(catalog_path)
    validate_plan(plan, catalog)
    result = AttemptResult.model_validate_json(raw["result.json"])
    if result.attempt.id != ATTEMPT_ID or result.attempt not in plan.attempts:
        raise ValueError("Native repair cannot select another attempt")
    trace = TypeAdapter(tuple[JsonValue, ...]).validate_json(raw["provider.json"])
    exchange = Exchange.model_validate(trace[-1])
    state = ProviderResumeState(
        request=TypeAdapter(dict[str, JsonValue]).validate_json(exchange.request), trace=trace
    )
    if digest(state.model_dump(mode="json")) != STATE_SHA256:
        raise ValueError("Native ready request or prefix differs")
    with TemporaryDirectory(prefix="langbench-native-restore-proof-") as temporary:
        workspace = Path(temporary) / "work"
        catalog.materialize(catalog.variant(result.attempt.variant), workspace)
        public = tuple(
            RestoredFile(path=p.relative_to(workspace).as_posix(), contents=p.read_bytes())
            for p in sorted(workspace.rglob("*"))
            if p.is_file()
        )
    return NativeRestoration(
        parent_plan_sha256=PLAN_SHA256,
        parent_harness_digest=plan.harness_digest,
        parent_attempt=result.attempt,
        parent_started_at=result.started_at,
        child_attempt=result.attempt,
        child_plan_digest=digest(plan.model_dump(mode="json")),
        provider=state,
        turns=result.turns,
        tools=TypeAdapter(tuple[SavedTool, ...]).validate_json(raw["tools.json"]),
        compilation_checks=(),
        public_files=public,
        compilation_files=(),
        implementation_seconds=result.implementation_seconds,
        infrastructure_seconds=result.infrastructure_seconds,
        evidence=tuple(evidence),
        request_sha256=digest(state.request),
        trace_prefix_sha256=digest(list(trace)),
        retired_response_indices=(1,),
        parent_nexus_run_id=ORIGINAL_RUN,
        parent_result_sha256=RESULT_SHA256,
        known_wire_tokens=wire_tokens(trace),
        native_adapter_source_sha256=BASE_CLI_SHA256,
    )


def create_native_session(
    config: ModelConfig,
    api_key: str,
    client: httpx.Client,
    purpose: Purpose = Purpose.IMPLEMENT,
    trace_path: Path | None = None,
    resume: ProviderResumeState | None = None,
) -> NativeContinuation:
    if resume is None or trace_path is None:
        raise ProviderError("Native operational factory requires its approved restoration")
    return NativeContinuation(config, purpose, resume, trace_path)
