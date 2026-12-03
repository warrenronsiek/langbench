# @feature experiments
# @spec docs/features/experiments.md
# @entrypoint assess
# @boundary Typed tool-free assessments retain the session's opaque provider JSON trace.
import json
from decimal import Decimal
from typing import Literal

import httpx
from pydantic import JsonValue, ValidationError

from langbench.catalog.models import Record
from langbench.providers.api import ModelConfig, ProviderError, Purpose, Turn
from langbench.providers.session import create_session


class RequirementReview(Record):
    requirement: str
    verdict: Literal["met", "partial", "missing", "uncertain"]
    evidence: str


class Assessment(Record):
    summary: str
    requirements: tuple[RequirementReview, ...]
    limitations: tuple[str, ...]
    contradicts_executable_grade: bool


class JudgeResult(Record):
    config: ModelConfig
    status: Literal["assessed", "invalid_assessment", "provider_error"]
    assessment: Assessment | None
    turn: Turn | None
    cost_usd: Decimal | None
    error: str | None
    trace: tuple[JsonValue, ...] = ()


def assess(
    config: ModelConfig,
    api_key: str,
    client: httpx.Client,
    contract: str,
    reference: str,
    submission: str,
    evidence: str,
) -> JudgeResult:
    packet = json.dumps(
        {
            "public_contract": contract,
            "reference": reference,
            "submission": submission,
            "executable_evidence": evidence,
            "assessment_schema": Assessment.model_json_schema(),
        }
    )
    session = create_session(config, api_key, client, Purpose.ASSESS)
    turn = None
    assessment = None
    error = None
    status: Literal["assessed", "invalid_assessment", "provider_error"] = "assessed"
    try:
        turn = session.turn(packet, (), None if config.provider == "codex" else 4096, 120)
        if turn.calls or turn.termination != "complete":
            raise ValueError("judge did not finish a tool-free assessment")
        assessment = Assessment.model_validate_json(turn.text)
    except ProviderError as failure:
        status, error = "provider_error", str(failure)
    except (ValidationError, ValueError):
        status, error = "invalid_assessment", "judge returned no complete schema-valid assessment"
    finally:
        session.close()
    return JudgeResult(
        config=config,
        status=status,
        assessment=assessment,
        turn=turn,
        cost_usd=turn.usage.cost(config.pricing)
        if turn is not None and turn.usage is not None
        else None,
        error=error,
        trace=tuple(session.trace),
    )
