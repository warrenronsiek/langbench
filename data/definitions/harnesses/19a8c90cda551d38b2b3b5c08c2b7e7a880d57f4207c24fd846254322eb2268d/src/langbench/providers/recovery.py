# @feature providers
# @spec docs/features/providers.md
# @entrypoint ProviderRecovery
# @boundary HTTP status, Retry-After and failed provider envelopes are decoded here.
"""Recover pinned HTTP exchanges without accepting unusable model output."""

import json
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC
from email.utils import parsedate_to_datetime
from random import uniform
from threading import Condition, Event, Lock
from time import monotonic, sleep
from time import time as wall_time
from typing import Literal

import httpx
from pydantic import Field, JsonValue, RootModel, ValidationError, model_validator

from langbench.catalog.models import Record


class RecoveryPolicy(Record):
    strategy: Literal["until-success"] = "until-success"
    initial_backoff_seconds: float = Field(default=2, gt=0, allow_inf_nan=False)
    max_backoff_seconds: float = Field(default=60, gt=0, allow_inf_nan=False)
    route_parallelism: int = Field(default=2, ge=1, le=8)
    request_seconds: float = Field(default=60, gt=0, allow_inf_nan=False)

    @model_validator(mode="after")
    def validate_backoff(self) -> "RecoveryPolicy":
        if self.max_backoff_seconds < self.initial_backoff_seconds:
            raise ValueError("Maximum provider backoff must be at least the initial backoff")
        return self


class ProviderError(RuntimeError):
    pass


class ProviderBlocked(ProviderError):
    def __init__(self, message: str, infrastructure_seconds: float = 0) -> None:
        super().__init__(message)
        self.infrastructure_seconds = infrastructure_seconds


class ProviderDeadline(ProviderBlocked):
    """The caller's active implementation time expired after any provider wait."""


@dataclass
class _Route:
    condition: Condition = field(default_factory=Condition)
    active: int = 0
    failures: int = 0
    ready_at: float = 0

    def acquire(self, parallelism: int, cancelled: Event) -> float:
        started = monotonic()
        while True:
            if cancelled.is_set():
                raise ProviderBlocked("provider recovery cancelled")
            with self.condition:
                remaining = self.ready_at - monotonic()
                if self.active < parallelism and remaining <= 0:
                    self.active += 1
                    return monotonic() - started
            sleep(min(remaining, 1) if remaining > 0 else 0.1)

    def release(self) -> None:
        with self.condition:
            self.active -= 1
            self.condition.notify_all()

    def delay(self, policy: RecoveryPolicy, retry_after: float | None) -> float:
        with self.condition:
            self.failures += 1
            base = min(
                policy.max_backoff_seconds,
                policy.initial_backoff_seconds * 2 ** min(self.failures - 1, 60),
            )
            delay = max(uniform(base / 2, base), retry_after or 0)
            self.ready_at = max(self.ready_at, monotonic() + delay)
            return delay

    def succeeded(self) -> None:
        with self.condition:
            self.failures = 0


_ROUTES: dict[tuple[str, tuple[str, ...]], _Route] = {}
_ROUTE_LOCK = Lock()


def _retry_after(value: str | None) -> float | None:
    if value is None:
        return None
    try:
        parsed = float(value)
    except ValueError:
        try:
            date = parsedate_to_datetime(value)
            if date.tzinfo is None:
                date = date.replace(tzinfo=UTC)
            parsed = date.timestamp() - wall_time()
        except (ValueError, TypeError, OverflowError):
            return None
    return max(0, parsed) if 0 <= parsed < float("inf") else None


def _failed_envelope(raw: JsonValue) -> str | None:
    """Quarantine a failed exchange before any output can be accepted or decoded as actions."""
    if not isinstance(raw, dict):
        raise ProviderBlocked("provider returned an invalid response envelope")
    error = raw.get("error")
    failed = raw.get("status") in ("failed", "error") or error is not None
    if not failed:
        return None
    code = error.get("code") if isinstance(error, dict) else None
    if (
        code
        in (
            "server_error",
            "rate_limit_exceeded",
            "rate_limit_error",
            "overloaded_error",
            "timeout",
            "service_unavailable",
        )
        or isinstance(code, int)
        and (code == 429 or 500 <= code <= 599)
    ):
        return "failed_envelope:" + str(code)
    raise ProviderBlocked("provider returned a nonretryable failure envelope; repair required")


@dataclass(frozen=True)
class RecoveredResponse:
    raw: JsonValue
    infrastructure_seconds: float
    request_seconds: float


class ProviderRecovery:
    def __init__(
        self,
        policy: RecoveryPolicy,
        client: httpx.Client,
        trace: list[JsonValue],
        persist: Callable[[], None],
    ) -> None:
        self.policy = policy
        self.client = client
        self.trace = trace
        self.persist = persist
        self.cancelled = Event()

    def cancel(self) -> None:
        self.cancelled.set()

    def post(
        self,
        endpoint: str,
        headers: dict[str, str],
        payload: dict[str, JsonValue],
        pin: tuple[str, ...],
        timeout: float,
    ) -> RecoveredResponse:
        with _ROUTE_LOCK:
            route = _ROUTES.setdefault((endpoint, pin), _Route())
        turn_started = monotonic()
        attempt = 0
        try:
            while True:
                waited = route.acquire(self.policy.route_parallelism, self.cancelled)
                try:
                    attempt += 1
                    event: dict[str, JsonValue] = {
                        "request": payload,
                        "route_wait_seconds": waited,
                    }
                    self.trace.append(event)
                    self.persist()
                    started = monotonic()
                    retry_after = None
                    reason = ""
                    try:
                        response = self.client.post(
                            endpoint,
                            headers=headers,
                            json=payload,
                            timeout=min(timeout, self.policy.request_seconds),
                        )
                    except httpx.HTTPError as error:
                        event["transport_error"] = type(error).__name__
                        self.persist()
                        if not isinstance(
                            error,
                            (
                                httpx.TimeoutException,
                                httpx.NetworkError,
                                httpx.RemoteProtocolError,
                            ),
                        ):
                            raise ProviderBlocked(
                                "nonretryable provider transport failure ("
                                + type(error).__name__
                                + ")"
                            ) from None
                        reason = "transport:" + type(error).__name__
                    else:
                        event["status_code"] = response.status_code
                        self.persist()
                        if response.status_code != 200:
                            if (
                                response.status_code != 429
                                and not 500 <= response.status_code <= 599
                            ):
                                raise ProviderBlocked(
                                    f"provider HTTP {response.status_code}; repair required"
                                )
                            reason = "HTTP " + str(response.status_code)
                            retry_after = _retry_after(response.headers.get("Retry-After"))
                            if retry_after is not None:
                                event["retry_after_seconds"] = retry_after
                        else:
                            try:
                                raw = (
                                    RootModel[JsonValue].model_validate_json(response.content).root
                                )
                            except (ValidationError, ValueError, json.JSONDecodeError):
                                raise ProviderBlocked(
                                    "provider returned an invalid response envelope"
                                ) from None
                            event["response"] = raw
                            self.persist()
                            if self.cancelled.is_set():
                                raise ProviderBlocked("provider recovery cancelled")
                            reason = _failed_envelope(raw) or ""
                            if not reason:
                                route.succeeded()
                                return RecoveredResponse(
                                    raw, max(0, started - turn_started), monotonic() - started
                                )
                    delay = route.delay(self.policy, retry_after)
                    event["recovery"] = {
                        "action": "retry",
                        "reason": reason,
                        "attempt": attempt,
                        "delay_seconds": delay,
                        "request_seconds": monotonic() - started,
                    }
                    self.persist()
                finally:
                    route.release()
        except ProviderBlocked as error:
            error.infrastructure_seconds = max(0, monotonic() - turn_started)
            raise
