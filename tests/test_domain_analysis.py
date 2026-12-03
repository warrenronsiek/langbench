# @feature reporting
# @spec docs/features/reporting.md
# @boundary Synthetic saved artifacts validate measurement; no specimen is executed.
import hashlib
import json
from pathlib import Path
from typing import Any

import pytest


def sha(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def population(tmp_path: Path) -> tuple[Path, Path, Path, dict[str, Any]]:
    from langbench.catalog.models import Language
    from langbench.catalog.store import Catalog
    from langbench.experiments.plan import ExperimentConfig, freeze
    from langbench.providers.api import ModelConfig

    catalog = tmp_path / "catalog"
    for domain, misleading in [("business", "algorithm"), ("cs", "customer")]:
        for index in range(10):
            task = f"{misleading}-{index}"
            folder = catalog / task
            folder.mkdir(parents=True)
            cases = [
                dict(id="old", kind="regression", requirement="old", stdin="x", stdout="1"),
                dict(id="new", kind="feature", requirement="new", stdin="y", stdout="2"),
            ]
            (folder / "task.json").write_text(
                json.dumps(dict(id=task, title=task, domain=domain, cases=cases))
            )
            (folder / "contract.md").write_text("business or technical maintenance")
            for language in Language:
                extension = dict(python="py", javascript="mjs", rust="rs", c="h")[str(language)]
                for representation in ("plain", "golfed"):
                    p = folder / "variants" / language / representation
                    (p / "starter").mkdir(parents=True)
                    (p / "starter" / f"solution.{extension}").write_text(
                        "never execute this specimen\n"
                    )
                    (p / "variant.json").write_text(
                        json.dumps(
                            dict(
                                task=task,
                                language=str(language),
                                representation=representation,
                                source=f"solution.{extension}",
                                build="compiler",
                                run="program",
                            )
                        )
                    )
    config = ExperimentConfig(
        name="synthetic-domain",
        completion="compile-gated",
        models={f"m{i}": ModelConfig(provider="responses", model=f"model-{i}") for i in range(4)},
    )
    plan = freeze(config, Catalog(catalog), "sha256:unit-test-image")
    plan_path = tmp_path / "plan.json"
    plan_path.write_text(plan.model_dump_json())
    results = tmp_path / "attempts"
    results.mkdir()
    approval = dict(
        status="ROOT_APPROVED_PARTIAL_DOMAIN_ANALYSIS",
        plan_sha256=sha(plan_path.read_bytes()),
        results_path=str(results.resolve()),
        reason="Synthetic partial measurement test",
    )
    (tmp_path / "partial-analysis-approval.json").write_text(json.dumps(approval))
    return plan_path, results, catalog, plan.model_dump(mode="json")


def selected(plan: dict[str, Any], task: str, language: str, representation: str) -> dict[str, Any]:
    return next(
        a
        for a in plan["attempts"]
        if a["model"] == "m0"
        and a["repetition"] == 0
        and a["variant"] == f"{task}/{language}/{representation}"
    )


def save_result(
    results: Path, plan: dict[str, Any], attempt: dict[str, Any], correct: bool
) -> None:
    source = b"changed source - never execute\n"
    path = results / attempt["id"]
    path.mkdir()
    (path / "submission.txt").write_bytes(source)
    command = dict(status="exited", exit_code=0, stdout="", stderr="", seconds=0.1)
    check = dict(after_turn=1, source_sha256=sha(source), build=command, feedback=None)
    grade = dict(
        build=command,
        execution={**command, "stdout": "1\n" + ("2\n" if correct else "9\n")},
        protocol_error=None,
        cases=[
            dict(
                id="old",
                kind="regression",
                requirement="old",
                expected="1",
                actual="1",
                passed=True,
            ),
            dict(
                id="new",
                kind="feature",
                requirement="new",
                expected="2",
                actual="2" if correct else "9",
                passed=correct,
            ),
        ],
    )
    result = dict(
        schema_version=1,
        attempt=attempt,
        started_at="2026-11-08T00:00:00Z",
        image=plan["image"],
        catalog_digest=plan["catalog_digest"],
        harness_digest=plan["harness_digest"],
        prompt_digest=sha(b"prompt"),
        source_digest=sha(source),
        status="completed",
        error=None,
        turns=[
            dict(
                text="DONE",
                calls=[],
                usage=dict(input=10, output=5),
                model="model-0",
                stop="completed",
                termination="complete",
            )
        ],
        tool_calls=0,
        implementation_seconds=2.0,
        infrastructure_seconds=7.0,
        grade=grade,
        total_tokens=None,
        cost_usd=None,
        known_tokens=15,
        known_cost_usd="0",
        compilation_checks=[check],
    )
    (path / "result.json").write_text(json.dumps(result))
    (path / "compilation-checks.json").write_text(json.dumps([check]))
    (path / "prompt.txt").write_text("prompt")


def event(tokens: int, cost: str) -> dict[str, Any]:
    return dict(
        request=dict(model="model-0"),
        status_code=200,
        response=dict(usage=dict(input_tokens=tokens, output_tokens=5, cost=cost)),
    )


def test_domain_projection_retains_all_factors_pending_retries_and_actual_accounting(
    tmp_path: Path,
) -> None:
    from scripts.domain_analysis import project

    plan_path, results, catalog, plan = population(tmp_path)
    a = selected(plan, "algorithm-0", "python", "plain")
    save_result(results, plan, a, True)
    (results / a["id"] / "provider.json").write_text(
        json.dumps([dict(request=dict(model="model-0"), status_code=503), event(10, "0.125")])
    )
    b = selected(plan, "algorithm-0", "python", "golfed")
    save_result(results, plan, b, False)
    (results / b["id"] / "provider.json").write_text(json.dumps([event(20, "0.2")]))
    c = selected(plan, "customer-0", "python", "plain")
    save_result(results, plan, c, True)
    (results / c["id"] / "provider.json").write_text(json.dumps([event(5, "0.4")]))
    pending = selected(plan, "algorithm-0", "rust", "plain")
    d = results / pending["id"]
    d.mkdir()
    (d / "provider.json").write_text(
        json.dumps([event(5, "0.3"), dict(request=dict(model="model-0"), status_code=400)])
    )
    (d / "pending-state.json").write_text(
        json.dumps(
            dict(
                state="provider-blocked",
                attempt=pending,
                started_at="2026-11-08T00:00:00Z",
                image=plan["image"],
                catalog_digest=plan["catalog_digest"],
                harness_digest=plan["harness_digest"],
                reason="repair required",
                next_prompt="",
                tool_results=[],
                implementation_seconds=1,
                infrastructure_seconds=9,
                compilation_checks=[],
                public_files={},
            )
        )
    )
    output = tmp_path / "report"
    project(plan_path, results, catalog, output)
    report = json.loads((output / "report.json").read_text())
    assert (
        report["totals"]["scheduled"] == 1920
        and report["totals"]["recorded"] == 3
        and report["totals"]["pending"] == 1917
    )
    assert len(report["groups"]) == 64 and {
        g["statistics"]["scheduled"] for g in report["groups"]
    } == {30}
    assert len(report["task_cells"]) == 640 and {
        g["statistics"]["scheduled"] for g in report["task_cells"]
    } == {3}
    assert report["totals"]["source_correct"] == 2 and report["totals"]["clean_changed_wrong"] == 1
    assert (
        report["totals"]["reported_charge_subtotal"] == "1.025"
        and report["totals"]["unavailable_request_charges"] == 2
    )
    assert report["totals"]["requests"] == 6 and report["totals"]["known_tokens_lower_bound"] == 60
    assert (
        report["totals"]["implementation_seconds_subtotal"] == 7
        and report["totals"]["infrastructure_seconds_subtotal"] == 30
    )
    rows = json.loads((output / "attempts.json").read_text())
    blocked = next(x for x in rows if x["id"] == pending["id"])
    assert blocked["status"] == "provider-blocked" and blocked["source_correct"] is None
    assert next(x for x in rows if x["id"] == a["id"])["domain"] == "business"
    pair = next(
        p
        for p in report["paired"]
        if p["axis"] == "representation"
        and p["model"] == "m0"
        and p["domain"] == "business"
        and p["language"] == "python"
    )
    assert (
        pair["statistics"]["scheduled_pairs"] == 30
        and pair["statistics"]["both_graded"]["pairs"] == 1
    )
    assert (
        pair["statistics"]["both_graded"]["left_only_success"] == 1
        and pair["statistics"]["unavailable_pairs"] == 29
    )
    assert all(p["axis"] in ("language", "representation") for p in report["paired"])
    assert report["totals"]["complete_reported_charge_total"] is None


def test_domain_projection_requires_authorization_and_final_compiler_source_binding(
    tmp_path: Path,
) -> None:
    from scripts.domain_analysis import project

    plan_path, results, catalog, plan = population(tmp_path)
    (tmp_path / "partial-analysis-approval.json").unlink()
    with pytest.raises(ValueError, match="closed|approval"):
        project(plan_path, results, catalog, tmp_path / "unauthorized")
    (tmp_path / "DRIVER-CLOSED.json").write_text(
        json.dumps(dict(all_invocations_closed=True, scheduled=1920, recorded=1, pending=1919))
    )
    attempt = selected(plan, "algorithm-0", "python", "plain")
    save_result(results, plan, attempt, True)
    (results / attempt["id"] / "provider.json").write_text(json.dumps([event(10, "0.1")]))
    data = json.loads((results / attempt["id"] / "result.json").read_text())
    data["compilation_checks"][-1]["source_sha256"] = "0" * 64
    (results / attempt["id"] / "result.json").write_text(json.dumps(data))
    with pytest.raises(ValueError, match="compil"):
        project(plan_path, results, catalog, tmp_path / "corrupt")


def test_saved_check_counts_preserve_kind_graded_denominators_and_unknown_rows(
    tmp_path: Path,
) -> None:
    from scripts.domain_analysis import project

    plan_path, results, catalog, plan = population(tmp_path)
    correct = selected(plan, "algorithm-0", "python", "plain")
    wrong = selected(plan, "algorithm-0", "python", "golfed")
    ungraded = selected(plan, "algorithm-0", "rust", "plain")
    pending = selected(plan, "algorithm-0", "c", "plain")
    for attempt, passed in [(correct, True), (wrong, False), (ungraded, False)]:
        save_result(results, plan, attempt, passed)
        (results / attempt["id"] / "provider.json").write_text(json.dumps([event(10, "0.1")]))
    path = results / ungraded["id"] / "result.json"
    result = json.loads(path.read_text())
    result.update(status="truncated", grade=None)
    path.write_text(json.dumps(result))

    output = tmp_path / "checks"
    report = project(plan_path, results, catalog, output).model_dump(mode="json")
    rows = {row["id"]: row for row in json.loads((output / "attempts.json").read_text())}
    assert rows[correct["id"]]["feature_checks"] == {"passed": 1, "total": 1}
    assert rows[wrong["id"]]["feature_checks"] == {"passed": 0, "total": 1}
    assert rows[wrong["id"]]["regression_checks"] == {"passed": 1, "total": 1}
    for attempt in (ungraded, pending):
        assert rows[attempt["id"]]["feature_checks"] is None
        assert rows[attempt["id"]]["regression_checks"] is None
    totals = report["totals"]
    assert (totals["scheduled"], totals["recorded"], totals["graded"], totals["pending"]) == (
        1920,
        3,
        2,
        1917,
    )
    assert totals["feature_checks"] == {"passed": 1, "total": 2}
    assert totals["regression_checks"] == {"passed": 2, "total": 2}
    business = next(row for row in report["domains"] if row["domain"] == "business")
    assert business["statistics"]["feature_checks"] == totals["feature_checks"]
    cs = next(row for row in report["domains"] if row["domain"] == "cs")
    assert cs["statistics"]["feature_checks"] == {"passed": 0, "total": 0}
    assert cs["statistics"]["graded"] == 0 and cs["statistics"]["pending"] == 960
    golf = next(
        group
        for group in report["groups"]
        if (group["model"], group["domain"], group["language"], group["representation"])
        == ("m0", "business", "python", "golfed")
    )
    assert golf["statistics"]["feature_checks"] == {"passed": 0, "total": 1}
    assert golf["statistics"]["regression_checks"] == {"passed": 1, "total": 1}


def test_domain_projection_rejects_unbound_grades_and_unplanned_billed_work(tmp_path: Path) -> None:
    from scripts.domain_analysis import project

    plan_path, results, catalog, plan = population(tmp_path)
    attempt = selected(plan, "algorithm-0", "python", "plain")
    save_result(results, plan, attempt, True)
    path = results / attempt["id"]
    (path / "provider.json").write_text(json.dumps([event(10, "0.1")]))
    result = json.loads((path / "result.json").read_text())
    result.update(status="budget_exhausted", source_digest=None)
    (path / "result.json").write_text(json.dumps(result))
    with pytest.raises(ValueError, match="source"):
        project(plan_path, results, catalog, tmp_path / "unbound")
    unplanned = results / "foreign-billed-work"
    unplanned.mkdir()
    (unplanned / "provider.json").write_text(json.dumps([event(10, "0.5")]))
    with pytest.raises(ValueError, match="Unplanned"):
        project(plan_path, results, catalog, tmp_path / "foreign")
