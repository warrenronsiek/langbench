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
from pydantic import Field

from langbench.catalog.models import Record
from langbench.catalog.store import Catalog
from langbench.execution.grading import Grade, grade, read_submission
from langbench.execution.sandbox import DockerSandbox
from langbench.experiments.plan import Attempt, Plan, validate_plan
from langbench.providers.api import ProviderError, ToolResult, Turn
from langbench.providers.session import create_session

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
) -> AttemptResult:
    validate_plan(plan, catalog)
    if attempt not in plan.attempts:
        raise ValueError("attempt is not in the frozen plan")
    destination.mkdir(parents=True, exist_ok=False)
    config = plan.config.models[attempt.model]
    budget = plan.config.budget
    variant = catalog.variant(attempt.variant)
    session = create_session(config, api_key, client)
    started_at = datetime.now(UTC).isoformat()
    started = time.monotonic()
    turns: list[Turn] = []
    tools: list[dict[str, str]] = []
    source_digest = None
    status: AttemptStatus = "budget_exhausted"
    error = None
    evaluation = None
    prompt = "Implement the change in TASK.md. The complete public module is in /work."
    prompt_digest = hashlib.sha256(prompt.encode()).hexdigest()
    implementation_seconds = 0.0
    try:
        sandbox = DockerSandbox(plan.image)
        with TemporaryDirectory(prefix="langbench-solver-") as temporary:
            workspace = Path(temporary) / "work"
            catalog.materialize(variant, workspace)
            (destination / "prompt.txt").write_text(prompt)
            results: tuple[ToolResult, ...] = ()
            for _ in range(budget.max_turns):
                remaining = budget.max_seconds - (time.monotonic() - started)
                known_tokens = _reported_tokens(turns)
                if remaining <= 0 or known_tokens >= budget.max_reported_tokens:
                    break
                turn = session.turn(
                    prompt,
                    results,
                    None
                    if budget.max_output_tokens == "provider-default"
                    else min(budget.max_output_tokens, budget.max_reported_tokens - known_tokens),
                    min(remaining, 120),
                )
                turns.append(turn)
                # Persist each provider turn before executing any model command.
                (destination / "provider.json").write_text(json.dumps(session.trace, indent=2))
                (destination / "turns.json").write_text(
                    "[" + ",".join(item.model_dump_json() for item in turns) + "]\n"
                )
                prompt = ""
                if turn.termination in ("refused", "truncated", "provider_error"):
                    status = turn.termination
                    if status == "provider_error":
                        error = "provider returned a non-success terminal envelope"
                    break
                if not turn.calls:
                    status = "completed"
                    break
                completed: list[ToolResult] = []
                for call in turn.calls:
                    remaining = budget.max_seconds - (time.monotonic() - started)
                    if remaining <= 0:
                        break
                    output = call.error
                    if output is None:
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
            implementation_seconds = time.monotonic() - started
            source = read_submission(workspace / variant.source)
            source_digest = hashlib.sha256(source.encode()).hexdigest()
            (destination / "submission.txt").write_text(source)
            evaluation = grade(catalog, variant, source, sandbox)
    except ProviderError as failure:
        status, error = "provider_error", str(failure)
    except (ValueError, UnicodeError, OSError) as failure:
        status, error = "submission_error", str(failure)
    except RuntimeError as failure:
        status, error = "infrastructure_error", str(failure)
    finally:
        session.close()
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
        implementation_seconds=implementation_seconds or time.monotonic() - started,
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
    )
    (destination / "result.json").write_text(result.model_dump_json(indent=2) + "\n")
    return result
