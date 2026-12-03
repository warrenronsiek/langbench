# @feature history
# @spec docs/features/history.md
# @boundary Tests decode external fixture/export JSON only for assertions.
import json
from pathlib import Path
from typing import cast

import pytest
from pydantic import JsonValue

from langbench.history.dataset import export_dataset


def write(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value))


def plan() -> dict[str, object]:
    return {
        "schema_version": 1,
        "config": {
            "name": "test-study",
            "models": {
                "small": {
                    "provider": "responses",
                    "model": "qwen/qwen3-14b",
                    "api_key_env": "DO_NOT_EXPORT_AUTH",
                    "endpoint": "https://user:SECRET_AUTH@example.com/v1?key=SECRET_AUTH",
                }
            },
        },
        "image": "sha256:image",
        "catalog_digest": "catalog",
        "harness_digest": "harness",
        "attempts": [
            {"id": "one", "variant": "task/python/plain", "model": "small", "repetition": 0},
            {"id": "retained", "variant": "task/python/plain", "model": "small", "repetition": 1},
        ],
    }


def result(status: str = "completed") -> dict[str, object]:
    process = {
        "status": "exited",
        "exit_code": 0,
        "seconds": 0.5,
        "stdout": "DO_NOT_EXPORT_STDOUT",
        "stderr": "DO_NOT_EXPORT_DIAGNOSTIC",
    }
    return {
        "schema_version": 1,
        "attempt": {"id": "one", "variant": "task/python/plain", "model": "small", "repetition": 0},
        "started_at": "2026-01-01T00:00:00Z",
        "image": "sha256:image",
        "catalog_digest": "catalog",
        "harness_digest": "harness",
        "prompt_digest": "prompt",
        "source_digest": "source",
        "status": status,
        "error": "DO_NOT_EXPORT_RAW_ERROR",
        "turns": [
            {
                "text": "DO_NOT_EXPORT_MODEL_TEXT",
                "calls": [{"command": "DO_NOT_EXPORT_SOURCE"}],
                "usage": {"input": 5, "output": 3},
                "model": "qwen/qwen3-14b",
                "stop": "DO_NOT_EXPORT_UNKNOWN_STOP",
                "termination": "complete",
            }
        ],
        "tool_calls": 1,
        "implementation_seconds": 2.5,
        "grade": {
            "build": process,
            "execution": process,
            "cases": [
                {
                    "id": "c",
                    "kind": "feature",
                    "requirement": "feature",
                    "expected": "expected",
                    "actual": "actual",
                    "passed": False,
                }
            ],
            "protocol_error": "DO_NOT_EXPORT_PROTOCOL_TEXT",
        },
        "total_tokens": None,
        "known_tokens": 8,
        "cost_usd": None,
        "known_cost_usd": "0.100000000000000001",
        "compilation_checks": [
            {
                "after_turn": 1,
                "source_sha256": "source",
                "build": process,
                "feedback": "DO_NOT_EXPORT_FEEDBACK",
            }
        ],
    }


def rows(output: Path, table: str) -> list[dict[str, JsonValue]]:
    return [
        json.loads(line)
        for p in sorted(output.glob(f"{table}-*.jsonl"))
        for line in p.read_text().splitlines()
    ]


def test_export_preserves_measurements_revisions_and_aliases_without_solver_content(
    tmp_path: Path,
) -> None:
    source, output = tmp_path / "results", tmp_path / "dataset"
    write(source / "run/plan.json", plan())
    write(source / "run/attempts/one/result.json", result())
    write(source / "run/retired/result.json", result("provider_error"))
    write(source / "run/sealed-copy/result.json", result("provider_error"))
    write(
        source / "run/continuation.json",
        {
            "slots": [
                {
                    "kind": "retained",
                    "child_attempt_id": "retained",
                    "parent_attempt_id": "one",
                    "result": {
                        "path": "/Users/private/SECRET_PATH",
                        "sha256": "parent-sha",
                        "bytes": 4,
                    },
                }
            ]
        },
    )
    manifest = export_dataset(source, output)
    observed = rows(output, "attempts")
    assert manifest.counts.attempt_versions == 2
    assert manifest.counts.attempt_ids == 1
    assert sorted(len(cast(list[JsonValue], r["source_aliases"])) for r in observed) == [1, 2]
    assert observed[0]["known_cost_usd"] == "0.100000000000000001"
    assert observed[0]["cost_usd"] is None
    assert observed[0]["infrastructure_seconds"] is None
    usage = cast(dict[str, JsonValue], rows(output, "turns")[0]["usage"])
    assert usage["cache_write_input"] is None
    assert rows(output, "cases")[0]["actual"] == "actual"
    assert rows(output, "slots")[1]["state"] == "lineage-only"
    text = "\n".join(p.read_text() for p in output.rglob("*") if p.is_file())
    assert "DO_NOT_EXPORT" not in text
    assert "SECRET_AUTH" not in text and "/Users/private" not in text
    config = cast(dict[str, JsonValue], rows(output, "plans")[0]["config"])
    models = cast(dict[str, JsonValue], config["models"])
    assert cast(dict[str, JsonValue], models["small"])["endpoint"] == "https://example.com/v1"
    with pytest.raises(FileExistsError):
        export_dataset(source, output)


def test_wire_accounting_layers_pending_and_judge_verdicts_are_preserved(tmp_path: Path) -> None:
    source, output = tmp_path / "results", tmp_path / "dataset"
    write(source / "run/plan.json", plan())
    write(source / "run/attempts/one/result.json", result())
    write(
        source / "run/attempts/one/provider.json",
        [
            {
                "request": {"model": "qwen/qwen3-14b", "input": "DO_NOT_EXPORT_PROMPT"},
                "status_code": 429,
                "recovery": {"attempt": 1, "delay_seconds": 30},
            },
            {
                "request": {"model": "qwen/qwen3-14b"},
                "status_code": 200,
                "response": {
                    "model": "qwen/qwen3-14b",
                    "status": "completed",
                    "output": "DO_NOT_EXPORT_RESPONSE",
                    "usage": {
                        "input_tokens": 10,
                        "output_tokens": 2,
                        "cost": "0.000000000000000001",
                    },
                },
            },
            {
                "request": "DO_NOT_EXPORT_NATIVE_PACKET",
                "events": [
                    {
                        "type": "assistant",
                        "message": {
                            "id": "msg",
                            "model": "qwen/qwen3-14b",
                            "content": "DO_NOT_EXPORT_ASSISTANT",
                            "usage": {"input_tokens": 3, "output_tokens": 4},
                        },
                    },
                    {
                        "type": "result",
                        "is_error": False,
                        "usage": {"input_tokens": 3, "output_tokens": 4},
                        "total_cost_usd": "0.25",
                        "result": "DO_NOT_EXPORT_NATIVE_RESULT",
                    },
                ],
            },
        ],
    )
    write(
        source / "run/pending/pending-state.json",
        {
            "attempt": {
                "id": "retained",
                "variant": "task/python/plain",
                "model": "small",
                "repetition": 1,
            },
            "started_at": "2026-01-01",
            "implementation_seconds": 4,
            "infrastructure_seconds": 30,
            "next_prompt": "DO_NOT_EXPORT_NEXT_PROMPT",
        },
    )
    write(
        source / "run/assessments/one.json",
        {
            "config": {"provider": "responses", "model": "qwen/qwen3-14b"},
            "status": "assessed",
            "assessment": {
                "summary": "DO_NOT_EXPORT_JUDGE_NARRATIVE",
                "requirements": [
                    {
                        "requirement": "feature",
                        "verdict": "partial",
                        "evidence": "DO_NOT_EXPORT_JUDGE_CODE",
                    }
                ],
                "limitations": ["DO_NOT_EXPORT_LIMITATION"],
                "contradicts_executable_grade": True,
            },
            "turn": {"text": "DO_NOT_EXPORT_JUDGE_TURN", "usage": {"input": 8, "output": 4}},
            "cost_usd": None,
        },
    )
    write(
        source / "native/result.json",
        {
            "status": "exited",
            "exit_code": 0,
            "seconds": 1,
            "stdout": "DO_NOT_EXPORT_NATIVE_STDOUT",
            "stderr": "",
        },
    )
    manifest = export_dataset(source, output)
    requests = rows(output, "requests")
    assert len(requests) == 3
    assert requests[0]["usage"] is None
    assert cast(dict[str, JsonValue], requests[1]["usage"])["cost"] == "0.000000000000000001"
    assert [x["layer"] for x in rows(output, "native-events")] == ["assistant", "result"]
    assert rows(output, "judges")[0]["requirements"] == [
        {"requirement": "feature", "verdict": "partial"}
    ]
    assert manifest.counts.native_processes == 1
    assert manifest.counts.pending_snapshots == 1
    assert "DO_NOT_EXPORT" not in "\n".join(p.read_text() for p in output.rglob("*") if p.is_file())


def test_pending_and_judge_trace_measurements_are_not_dropped(tmp_path: Path) -> None:
    source, output = tmp_path / "results", tmp_path / "dataset"
    write(source / "run/plan.json", plan())
    write(
        source / "run/pending/pending-state.json",
        {
            "attempt": {
                "id": "one",
                "variant": "task/python/plain",
                "model": "small",
                "repetition": 0,
            },
            "started_at": "2026-01-01",
            "implementation_seconds": 2,
        },
    )
    trace = [
        {
            "request": {"model": "qwen/qwen3-14b", "input": "DO_NOT_EXPORT_PROMPT"},
            "status_code": 429,
            "recovery": {"attempt": 2, "delay_seconds": 45},
        }
    ]
    write(source / "run/pending/provider.json", trace)
    write(
        source / "run/assessments/one.json",
        {
            "config": {"provider": "responses", "model": "qwen/qwen3-14b"},
            "status": "provider_error",
            "assessment": None,
            "turn": None,
            "trace": trace,
        },
    )
    export_dataset(source, output)
    observed = rows(output, "requests")
    assert len(observed) == 2
    assert any(str(row["owner"]).startswith("pending:") for row in observed)
    assert any(str(row["owner"]).startswith("judge:") for row in observed)
    assert {row["status_code"] for row in observed} == {429}
    assert "DO_NOT_EXPORT" not in "\n".join(p.read_text() for p in output.rglob("*") if p.is_file())


def test_projection_numeric_accounting_preserves_decimal_precision(tmp_path: Path) -> None:
    source, output = tmp_path / "results", tmp_path / "dataset"
    source.mkdir()
    (source / "attempts.json").write_text(
        '[{"id":"one","recorded":true,"graded":true,"status":"completed",'
        '"accounting":{"reported_charge_subtotal":0.100000000000000001}}]'
    )
    export_dataset(source, output)
    measurement = cast(dict[str, JsonValue], rows(output, "projections")[0]["measurement"])
    accounting = cast(dict[str, JsonValue], measurement["accounting"])
    assert accounting["reported_charge_subtotal"] == "0.100000000000000001"


def test_wire_numeric_charge_preserves_all_reported_digits(tmp_path: Path) -> None:
    source, output = tmp_path / "results", tmp_path / "dataset"
    write(source / "run/plan.json", plan())
    write(source / "run/attempts/one/result.json", result())
    (source / "run/attempts/one/provider.json").write_text(
        '[{"request":{"model":"qwen/qwen3-14b"},"response":'
        '{"usage":{"input_tokens":1,"output_tokens":2,"cost":0.100000000000000001}}}]'
    )
    export_dataset(source, output)
    usage = cast(dict[str, JsonValue], rows(output, "requests")[0]["usage"])
    assert usage["cost"] == "0.100000000000000001"


def test_cache_reasoning_and_native_model_usage_layers_remain_distinct(tmp_path: Path) -> None:
    source, output = tmp_path / "results", tmp_path / "dataset"
    write(source / "run/plan.json", plan())
    write(source / "run/attempts/one/result.json", result())
    write(
        source / "run/attempts/one/provider.json",
        [
            {
                "request": {"model": "qwen/qwen3-14b"},
                "response": {
                    "usage": {
                        "input_tokens": 10,
                        "output_tokens": 8,
                        "input_tokens_details": {"cached_tokens": 3},
                        "output_tokens_details": {"reasoning_tokens": 2},
                    }
                },
            },
            {
                "request": "private packet",
                "events": [
                    {
                        "type": "result",
                        "duration_ms": 150,
                        "usage": {"input_tokens": 5, "output_tokens": 2},
                        "modelUsage": {
                            "qwen/qwen3-14b": {
                                "inputTokens": 7,
                                "outputTokens": 3,
                                "costUSD": "0.000000000000000001",
                            }
                        },
                    }
                ],
            },
        ],
    )
    export_dataset(source, output)
    usage = cast(dict[str, JsonValue], rows(output, "requests")[0]["usage"])
    assert cast(dict[str, JsonValue], usage["input_tokens_details"])["cached_tokens"] == 3
    assert cast(dict[str, JsonValue], usage["output_tokens_details"])["reasoning_tokens"] == 2
    native = rows(output, "native-events")[0]
    assert native["duration_ms"] == 150
    models = cast(dict[str, JsonValue], native["model_usage"])
    assert cast(dict[str, JsonValue], models["qwen/qwen3-14b"])["costUSD"] == "0.000000000000000001"
    assert cast(dict[str, JsonValue], native["usage"])["input_tokens"] == 5


def test_revision_grades_and_build_measurements_are_portable_and_deterministic(
    tmp_path: Path,
) -> None:
    source = tmp_path / "results"
    write(source / "run/plan.json", plan())
    value = result()
    grade = value["grade"]
    assert isinstance(grade, dict)
    write(source / "run/attempts/one/revisions/1/public-grade.json", grade)
    write(source / "run/attempts/one/compilation/1/build.json", grade["build"])
    first, second = tmp_path / "first", tmp_path / "second"
    export_dataset(source, first)
    assert rows(first, "saved-grades")[0]["attempt_id"] == "one"
    assert rows(first, "saved-processes")[0]["attempt_id"] == "one"
    assert rows(first, "cases")[0]["actual"] == "actual"
    export_dataset(source, second)
    assert {p.name: p.read_bytes() for p in first.iterdir()} == {
        p.name: p.read_bytes() for p in second.iterdir()
    }


def test_fresh_local_run_identity_and_closure_are_portable(tmp_path: Path) -> None:
    source, output = tmp_path / "local-run", tmp_path / "dataset"
    write(
        source / "run.json",
        {
            "run_id": "fresh-uuid",
            "recipe": "source-control-v1",
            "publication": "local",
            "started_at": "2026-01-01",
            "workers": 2,
            "subscription_runtime": "installed",
            "api_spend_limit": "0.100000000000000001",
            "runner_sha256": "runner-sha",
            "catalog": "/Users/private/catalogs/source-control-v1",
            "measurements": "/Users/private/data/runs/fresh-uuid",
            "arms": [{"label": "raw", "plan": "raw/plan.json", "scheduled": 2}],
        },
    )
    write(
        source / "closure.json",
        {
            "run_id": "fresh-uuid",
            "finished_at": "2026-01-02",
            "state": "completed",
            "scheduled": 2,
            "recorded": 2,
            "pending": 0,
            "statuses": {"completed": 2},
        },
    )
    export_dataset(source, output)
    assert rows(output, "runs")[0]["run_id"] == "fresh-uuid"
    assert rows(output, "runs")[0]["api_spend_limit"] == "0.100000000000000001"
    assert rows(output, "runs")[0]["runner_sha256"] == "runner-sha"
    assert rows(output, "closures")[0]["state"] == "completed"
    assert "/Users/private" not in "\n".join(p.read_text() for p in output.iterdir())


def test_verify_uses_only_exported_bytes_and_rejects_tampering(tmp_path: Path) -> None:
    from langbench.history.dataset import verify_dataset

    source, output = tmp_path / "results", tmp_path / "dataset"
    write(source / "run/plan.json", plan())
    export_dataset(source, output)
    source.rename(tmp_path / "original-inputs-unavailable")
    assert verify_dataset(output).counts.plans == 1
    shard = next(output.glob("plans-*.jsonl"))
    shard.write_bytes(shard.read_bytes() + b" ")
    with pytest.raises(ValueError, match="changed"):
        verify_dataset(output)


def test_transport_failure_categories_preserve_known_types_without_raw_error_text(
    tmp_path: Path,
) -> None:
    source, output = tmp_path / "results", tmp_path / "dataset"
    write(
        source / "orphan/provider.json",
        [
            {"request": {"model": "qwen/qwen3-14b"}, "transport_error": "ReadTimeout"},
            {
                "request": {"model": "qwen/qwen3-14b"},
                "transport_error": "DO_NOT_EXPORT_TRANSPORT_SOURCE",
            },
        ],
    )
    export_dataset(source, output)
    requests = rows(output, "requests")
    assert [r["transport_error_kind"] for r in requests] == ["ReadTimeout", "other"]
    assert "DO_NOT_EXPORT" not in "\n".join(p.read_text() for p in output.iterdir())
