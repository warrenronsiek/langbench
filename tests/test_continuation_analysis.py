# @feature reporting
# @spec docs/features/reporting.md
# @boundary Synthetic saved epochs/archives/context approvals; no specimen or model executes.
import hashlib
import json
import runpy
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any

import pytest

from langbench.catalog.store import Catalog
from langbench.experiments.continuation import build_continuation, restoration_starts
from langbench.experiments.plan import ExperimentConfig, freeze
from langbench.experiments.restoration import RestorationFile, load_restoration
from langbench.providers.api import (
    OPENROUTER_SHELL_SCHEMA,
    SYSTEM_PROMPT,
    TOOL_DESCRIPTION,
    ModelConfig,
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value))


def test_direct_cli_loads_pinned_calculator_from_unrelated_directory(tmp_path: Path) -> None:
    source = Path("scripts/continuation_analysis.py").resolve()
    completed = subprocess.run(
        [sys.executable, str(source), "--help"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert completed.returncode == 0, completed.stderr
    assert "--continuation" in completed.stdout and "--results" in completed.stdout


def test_saved_input_proof_cannot_silently_switch_versions_during_projection(
    tmp_path: Path,
) -> None:
    from scripts.continuation_analysis import SavedSnapshot

    path = tmp_path / "trace.json"
    path.write_text("[]")
    inputs = SavedSnapshot()
    assert inputs.read(path) == b"[]"
    path.write_text('[{"request":{}}]')
    with pytest.raises(ValueError, match="changed"):
        inputs.read(path)


@pytest.fixture
def epochs(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    helpers = runpy.run_path("tests/test_domain_analysis.py")
    _, _, catalog_root, seed = helpers["population"](tmp_path)
    catalog = Catalog(catalog_root)
    config = ExperimentConfig.model_validate(
        {
            **seed["config"],
            "name": "parent-analysis",
            "models": {
                key: {
                    **value,
                    "endpoint": "https://openrouter.ai/api/v1/responses",
                    "openrouter": {"only": ["synthetic"]},
                    "recovery": {"strategy": "until-success"},
                }
                for key, value in seed["config"]["models"].items()
            },
        }
    )
    old_source = {
        "harness/epoch.py": b"old core",
        "uv.lock": b"lock",
        "pyproject.toml": b"project",
        "containers/Dockerfile": b"runtime",
    }
    monkeypatch.setattr("langbench.experiments.plan.harness_evidence_files", lambda: old_source)
    parent = freeze(config, catalog, "sha256:synthetic-image")
    parent_root = tmp_path / "parent"
    attempts = parent_root / "attempts"
    (parent_root / "definition").mkdir(parents=True)
    attempts.mkdir()
    (parent_root / "plan.json").write_text(parent.model_dump_json())
    definition = parent_root / "definition/nexus-evidence.zip"
    with zipfile.ZipFile(definition, "w") as archive:
        archive.writestr("plan.json", parent.model_dump_json())
        for name, value in old_source.items():
            archive.writestr(name, value)
        for path in catalog.root.rglob("*"):
            if path.is_file():
                archive.writestr("tasks/" + str(path.relative_to(catalog.root)), path.read_bytes())
    data = parent.model_dump(mode="json")
    observations = []
    for index, attempt in enumerate(data["attempts"][:443]):
        helpers["save_result"](attempts, data, attempt, index % 5 == 0)
        directory = attempts / attempt["id"]
        event = helpers["event"](10, "0.01")
        event["request"]["model"] = config.models[attempt["model"]].model
        trace = [event]
        if index == 0:
            trace.insert(0, dict(request=event["request"], status_code=503))
            result = json.loads((directory / "result.json").read_text())
            result["status"] = "budget_exhausted"
            write(directory / "result.json", result)
        if index == 1:
            result = json.loads((directory / "result.json").read_text())
            result["status"] = "truncated"
            write(directory / "result.json", result)
        write(directory / "provider.json", trace)
        artifact = directory / "nexus-evidence.zip"
        with zipfile.ZipFile(artifact, "w") as archive:
            for path in directory.iterdir():
                if path.name != artifact.name:
                    archive.writestr("attempt/" + path.name, path.read_bytes())
        result = json.loads((directory / "result.json").read_text())
        observations.append(
            dict(
                attempt_id=attempt["id"],
                result_sha256=sha(directory / "result.json"),
                source_sha256=result["source_digest"],
                status=result["status"],
                audit_issues=[],
                archive=dict(
                    artifact_id="langbench-" + sha(artifact)[:24] + "-evidence",
                    sha256=sha(artifact),
                    bytes=artifact.stat().st_size,
                    download_exact=True,
                    crc_passed=True,
                ),
            )
        )
    monkeypatch.setattr(
        "langbench.experiments.plan.harness_evidence_files",
        lambda: {**old_source, "harness/epoch.py": b"new core"},
    )
    child = freeze(config.model_copy(update={"name": "child-analysis"}), catalog, parent.image)
    child_root = tmp_path / "child"
    child_root.mkdir()
    child_results = child_root / "attempts"
    child_results.mkdir()
    child_path = child_root / "plan.json"
    child_path.write_text(child.model_dump_json())
    old_factors = {(a.variant, a.model, a.repetition): a for a in parent.attempts}
    new_factors = {(a.variant, a.model, a.repetition): a for a in child.attempts}
    approvals = {}
    for number, previous in enumerate(parent.attempts[443:448]):
        directory = attempts / previous.id
        directory.mkdir()
        public = directory / "pending-workspace"
        catalog.materialize(catalog.variant(previous.variant), public)
        initial = "Implement the change in TASK.md. The complete public module is in /work."
        (directory / "prompt.txt").write_text(initial)
        model = config.models[previous.model]

        def request(items: list[Any], configured: ModelConfig) -> dict[str, Any]:
            routing = configured.openrouter
            assert routing is not None
            return dict(
                model=configured.model,
                instructions=SYSTEM_PROMPT,
                input=items,
                store=False,
                max_output_tokens=config.budget.max_output_tokens,
                provider=routing.model_dump(mode="json"),
                tools=[
                    dict(
                        type="function",
                        name="shell",
                        strict=True,
                        description=TOOL_DESCRIPTION,
                        parameters=OPENROUTER_SHELL_SCHEMA,
                    )
                ],
            )

        call = dict(
            type="function_call",
            call_id="old-call",
            name="shell",
            arguments='{"command":"cat /work/TASK.md"}',
        )
        tool = dict(id="old-call", command="cat /work/TASK.md", output="saved feedback")
        response = dict(
            model=model.model,
            status="completed",
            output=[call],
            usage=dict(input_tokens=2, output_tokens=1, cost=0.02),
        )
        ready = request(
            [
                dict(role="user", content=initial),
                call,
                dict(type="function_call_output", call_id="old-call", output="saved feedback"),
            ],
            model,
        )
        failed = dict(
            model=model.model,
            status="failed",
            error=dict(code="server_error"),
            output=[dict(type="text", text="The")],
            usage=dict(input_tokens=5, output_tokens=1, cost="0.03"),
        )
        trace = [
            dict(
                request=request([dict(role="user", content=initial)], model),
                route_wait_seconds=0.123456789,
                status_code=200,
                response=response,
            ),
            dict(request=ready, status_code=200, response=failed),
        ]
        write(directory / "provider.json", trace)
        turn = dict(
            text="",
            calls=[dict(id="old-call", name="shell", command=tool["command"])],
            usage=dict(input=2, output=1),
            model=model.model,
            stop="completed",
            termination="tool_use",
            infrastructure_seconds=1,
        )
        write(directory / "turns.json", [turn])
        write(directory / "tools.json", [tool])
        inventory = {
            str(path.relative_to(public)): dict(state="saved", detail=sha(path))
            for path in public.rglob("*")
            if path.is_file()
        }
        write(
            directory / "pending-state.json",
            dict(
                state="provider-blocked",
                attempt=previous.model_dump(mode="json"),
                started_at="2026-11-08T00:00:00Z",
                image=parent.image,
                catalog_digest=parent.catalog_digest,
                harness_digest=parent.harness_digest,
                reason="original pause",
                next_prompt="",
                tool_results=[dict(id=tool["id"], output=tool["output"])],
                implementation_seconds=10.123456789,
                infrastructure_seconds=50.987654321,
                compilation_checks=[],
                public_files=inventory,
            ),
        )
        files = tuple(
            RestorationFile(
                path=str(path.relative_to(directory)), sha256=sha(path), bytes=path.stat().st_size
            )
            for path in sorted(directory.rglob("*"))
            if path.is_file()
        )
        selected = new_factors[previous.variant, previous.model, previous.repetition]
        restored = load_restoration(
            parent_root / "plan.json",
            directory,
            child,
            selected,
            sha(parent_root / "plan.json"),
            files,
        )
        approval = tmp_path / f"approval-{number}.json"
        write(
            approval,
            dict(
                approved=True,
                parent_attempt_id=previous.id,
                request_sha256=restored.request_sha256,
                trace_prefix_sha256=restored.trace_prefix_sha256,
                files=[f.model_dump(mode="json") for f in files],
            ),
        )
        approvals[previous.id] = approval
    write(
        parent_root / "DRIVER-CLOSED.json",
        dict(
            scheduled=1920,
            recorded=443,
            pending=1477,
            all_invocations_closed=True,
            recorded_attempt_retries=0,
            partial_attempts=list(approvals),
            plan_sha256=sha(parent_root / "plan.json"),
            finished_at="2026-11-08T01:00:00Z",
        ),
    )
    audit = parent_root / "audit.json"
    write(
        audit,
        dict(
            canonical_run_id="langbench-" + sha(definition)[:24] + "-run",
            plan_sha256=sha(parent_root / "plan.json"),
            scheduled_denominator=1920,
            recorded=443,
            audited=443,
            pending=1477,
            writers_closed=True,
            archive_verified_attempts=443,
            audit_issues=[],
            definition_download=dict(
                artifact_id="langbench-" + sha(definition)[:24] + "-evidence",
                sha256=sha(definition),
                bytes=definition.stat().st_size,
                download_exact=True,
                crc_passed=True,
            ),
            observations=observations,
        ),
    )
    manifest = build_continuation(parent_root, child_path, catalog, audit, approvals)
    sidecar = child_root / "continuation.json"
    sidecar.write_text(manifest.model_dump_json())
    write(
        child_root / "partial-analysis-approval.json",
        dict(
            status="ROOT_APPROVED_PARTIAL_CONTINUATION_ANALYSIS",
            plan_sha256=sha(child_path),
            continuation_manifest_sha256=sha(sidecar),
            results_path=str(child_results.resolve()),
            reason="Synthetic saved accounting only",
        ),
    )
    return dict(
        root=tmp_path,
        parent=parent,
        parent_root=parent_root,
        child=child,
        child_root=child_root,
        results=child_results,
        catalog=catalog_root,
        plan=child_path,
        sidecar=sidecar,
        manifest=manifest,
        helpers=helpers,
        old_factors=old_factors,
    )


def test_partial_combined_projection_retains_actual_ids_all_factors_and_old_pending_cost(
    epochs: dict[str, Any],
) -> None:
    from scripts.continuation_analysis import project

    e = epochs
    output = e["root"] / "report"
    report = project(e["plan"], e["results"], e["catalog"], e["sidecar"], output)
    assert (report.totals.scheduled, report.totals.recorded, report.totals.pending) == (
        1920,
        443,
        1477,
    )
    assert len(report.groups) == 64 and {g.statistics.scheduled for g in report.groups} == {30}
    assert len(report.task_cells) == 640 and {
        g.statistics.scheduled for g in report.task_cells
    } == {3}
    assert (
        report.totals.requests == 454 and report.totals.reported_charge_subtotal.__str__() == "4.68"
    )
    assert report.totals.unavailable_request_charges == 1
    rows = {row["id"]: row for row in json.loads((output / "attempts.json").read_text())}
    assert rows[e["parent"].attempts[0].id]["status"] == "budget_exhausted"
    assert rows[e["parent"].attempts[1].id]["status"] == "truncated"
    lineage = json.loads((output / "source-lineage.json").read_text())
    assert (
        len(lineage["slots"]) == 1920
        and lineage["retained"] == 443
        and lineage["continued"] == 5
        and lineage["fresh"] == 1472
    )
    assert (
        sum(slot["accounting_source"] == "parent-prefix-pending" for slot in lineage["slots"]) == 5
    )
    assert {slot["observation_id"] for slot in lineage["slots"] if slot["role"] == "retained"} == {
        a.id for a in e["parent"].attempts[:443]
    }
    origin = json.loads((output / "manifest.json").read_text())
    assert origin["continuation_manifest_sha256"] == sha(e["sidecar"])
    assert origin["source_lineage_sha256"] == sha(output / "source-lineage.json")


def test_child_cumulative_trace_replaces_old_prefix_once_and_keeps_cross_epoch_pairs(
    epochs: dict[str, Any],
) -> None:
    from scripts.continuation_analysis import project

    e = epochs
    manifest = e["manifest"]
    child = e["child"]
    continued = manifest.restorations[0]
    selected = next(a for a in child.attempts if a.id == continued.child_attempt_id)
    restored = restoration_starts(manifest, (selected,))[selected.id]
    e["helpers"]["save_result"](
        e["results"], child.model_dump(mode="json"), selected.model_dump(mode="json"), True
    )
    directory = e["results"] / selected.id
    prefix = json.loads(json.dumps(restored.provider.trace))
    event = e["helpers"]["event"](10, "0.04")
    event["request"]["model"] = child.config.models[selected.model].model
    write(
        directory / "provider.json",
        prefix + [dict(request=event["request"], status_code=503), event],
    )
    result = json.loads((directory / "result.json").read_text())
    result["turns"] = [t.model_dump(mode="json") for t in restored.turns] + result["turns"]
    result["tool_calls"] = len(restored.tools)
    result["implementation_seconds"] = 12
    result["infrastructure_seconds"] = 51
    result["started_at"] = "2026-11-08T01:01:00Z"
    result["compilation_checks"][-1]["after_turn"] = 2
    write(directory / "result.json", result)
    write(directory / "compilation-checks.json", result["compilation_checks"])
    write(directory / "tools.json", [t.model_dump(mode="json") for t in restored.tools])
    write(directory / "restoration.json", restored.receipt(child, result["started_at"]))
    retained_factors = {(a.variant, a.model, a.repetition): a for a in e["parent"].attempts[:443]}
    pair = None
    for slot in manifest.fresh:
        a = next(a for a in child.attempts if a.id == slot.child_attempt_id)
        task, language, representation = a.variant.split("/")
        opposite = "golfed" if representation == "plain" else "plain"
        other = retained_factors.get((f"{task}/{language}/{opposite}", a.model, a.repetition))
        if other is not None:
            pair = (a, other)
            break
    assert pair is not None
    fresh, parent_other = pair
    e["helpers"]["save_result"](
        e["results"], child.model_dump(mode="json"), fresh.model_dump(mode="json"), False
    )
    fresh_event = e["helpers"]["event"](10, "0.03")
    fresh_event["request"]["model"] = child.config.models[fresh.model].model
    write(e["results"] / fresh.id / "provider.json", [fresh_event])
    output = e["root"] / "combined"
    report = project(e["plan"], e["results"], e["catalog"], e["sidecar"], output)
    assert report.totals.recorded == 445 and report.totals.requests == 457
    assert (
        str(report.totals.reported_charge_subtotal) == "4.75"
        and report.totals.unavailable_request_charges == 2
    )
    assert any(
        {p.left_id, p.right_id} == {fresh.id, parent_other.id}
        for contrast in report.paired
        for p in contrast.pairs
    )
    lineage = json.loads((output / "source-lineage.json").read_text())["slots"]
    assert sum(slot["accounting_source"] == "parent-prefix-pending" for slot in lineage) == 4
    row = next(slot for slot in lineage if slot["observation_id"] == selected.id)
    assert row["accounting_source"] == "child-cumulative" and row["trace_prefix_requests"] == 2
    assert row["parent_started_at"] == "2026-11-08T00:00:00Z"
    assert row["resumed_at"] == "2026-11-08T01:01:00Z"
    assert row["carried_active_seconds"] == pytest.approx(10.123456789)
    assert row["carried_infrastructure_seconds"] == pytest.approx(50.987654321)
    assert row["repair_gap_seconds"] == pytest.approx(3598.88888889)
    result["implementation_seconds"] = 1
    write(directory / "result.json", result)
    with pytest.raises(ValueError, match="clocks|reset"):
        project(e["plan"], e["results"], e["catalog"], e["sidecar"], e["root"] / "reset")
    result["implementation_seconds"] = 12
    write(directory / "result.json", result)
    events = json.loads((directory / "provider.json").read_text())
    events[0]["response"]["usage"]["cost"] = "999"
    write(directory / "provider.json", events)
    with pytest.raises(ValueError, match="prefix"):
        project(e["plan"], e["results"], e["catalog"], e["sidecar"], e["root"] / "tampered")


def test_combined_projection_requires_bound_approval_or_closed_logical_population(
    epochs: dict[str, Any],
) -> None:
    from scripts.continuation_analysis import project

    e = epochs
    (e["child_root"] / "partial-analysis-approval.json").unlink()
    with pytest.raises(ValueError, match="approval|closed"):
        project(e["plan"], e["results"], e["catalog"], e["sidecar"], e["root"] / "unapproved")
    write(
        e["child_root"] / "DRIVER-CLOSED.json",
        dict(
            all_invocations_closed=True,
            scheduled=1920,
            recorded=443,
            pending=1477,
            recorded_attempt_retries=0,
            partial_attempts=[],
            plan_sha256=sha(e["plan"]),
            continuation_manifest_sha256="wrong",
        ),
    )
    with pytest.raises(ValueError, match="binding|continuation"):
        project(e["plan"], e["results"], e["catalog"], e["sidecar"], e["root"] / "unbound")
