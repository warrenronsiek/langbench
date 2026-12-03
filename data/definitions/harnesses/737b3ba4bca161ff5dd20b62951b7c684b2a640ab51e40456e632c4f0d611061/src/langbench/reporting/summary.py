# @feature reporting
# @spec docs/features/reporting.md
# @entrypoint summarize
from collections import Counter, defaultdict
from decimal import Decimal

from pydantic import Field

from langbench.catalog.models import ProblemDomain, Record
from langbench.experiments.runner import AttemptResult, AttemptStatus


class Observation(Record):
    group: str
    task: str
    status: AttemptStatus
    graded: bool
    success: bool
    tokens: int | None
    cost_usd: Decimal | None
    domain: ProblemDomain | None = None
    known_tokens: int | None = Field(default=None, ge=0)
    known_cost_usd: Decimal | None = Field(default=None, ge=0)

    @classmethod
    def from_result(cls, result: AttemptResult) -> "Observation":
        task, language, naming = result.attempt.variant.split("/")
        known_tokens = result.known_tokens
        if known_tokens is None:
            known_tokens = (
                result.total_tokens
                if result.total_tokens is not None
                else sum(turn.usage.total for turn in result.turns if turn.usage is not None)
            )
        return cls(
            group=(
                f"{result.attempt.model}/{result.attempt.domain}/{language}/{naming}"
                if result.attempt.domain is not None
                else f"{result.attempt.model}/{language}/{naming}"
            ),
            domain=result.attempt.domain,
            task=task,
            status=result.status,
            graded=result.grade is not None,
            success=result.grade is not None and result.grade.success,
            tokens=result.total_tokens,
            cost_usd=result.cost_usd,
            known_tokens=known_tokens,
            known_cost_usd=result.known_cost_usd
            if result.known_cost_usd is not None
            else result.cost_usd,
        )


class Summary(Record):
    group: str
    attempts: int
    distinct_tasks: int
    graded: int
    successes: int
    observed_success_rate: float
    graded_success_rate: float | None
    known_tokens: int
    unknown_usage: int
    known_cost_usd: Decimal
    unknown_cost: int
    cost_per_success_usd: Decimal | None
    outcomes: dict[AttemptStatus, int]


def summarize(observations: tuple[Observation, ...]) -> tuple[Summary, ...]:
    groups: dict[str, list[Observation]] = defaultdict(list)
    for observation in observations:
        groups[observation.group].append(observation)
    output: list[Summary] = []
    for group, rows in sorted(groups.items()):
        successes = sum(row.success for row in rows)
        graded = sum(row.graded for row in rows)
        complete_cost = sum((row.cost_usd for row in rows if row.cost_usd is not None), Decimal(0))
        known_costs = [
            row.known_cost_usd if row.known_cost_usd is not None else row.cost_usd for row in rows
        ]
        known_cost = sum((cost for cost in known_costs if cost is not None), Decimal(0))
        unknown_cost = sum(row.cost_usd is None for row in rows)
        output.append(
            Summary(
                group=group,
                attempts=len(rows),
                distinct_tasks=len({row.task for row in rows}),
                graded=graded,
                successes=successes,
                observed_success_rate=successes / len(rows),
                graded_success_rate=successes / graded if graded else None,
                known_tokens=sum(
                    row.known_tokens if row.known_tokens is not None else row.tokens or 0
                    for row in rows
                ),
                unknown_usage=sum(row.tokens is None for row in rows),
                known_cost_usd=known_cost,
                unknown_cost=unknown_cost,
                cost_per_success_usd=complete_cost / successes
                if successes and not unknown_cost
                else None,
                outcomes=dict(Counter(row.status for row in rows)),
            )
        )
    return tuple(output)
