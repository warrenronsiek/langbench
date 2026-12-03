# @feature history
# @spec docs/features/history.md
"""Local preregistration checks; no provider, Docker or Nexus calls."""

import hashlib
import json
import zipfile
from datetime import UTC, datetime
from pathlib import Path

import pytest

from langbench.catalog.store import Catalog
from langbench.execution.grading import CaseResult, FixtureValidation, Grade
from langbench.execution.sandbox import CommandResult
from langbench.experiments.plan import ExperimentConfig, Plan, freeze
from langbench.history.nexus import VerificationEvidence, _archive_evidence
from langbench.providers.api import ModelConfig
from scripts.java_feedback_prereg import bind_definition, verify_native


def _fixture(tmp_path: Path) -> Catalog:
    root = tmp_path / "catalog"
    task = root / "cs-fixture"
    task.mkdir(parents=True)
    (task / "contract.md").write_text("Same tiny task in each representation.\n")
    cases = [
        {"id": name, "kind": kind, "requirement": "same", "stdin": str(i), "stdout": str(i)}
        for i, (name, kind) in enumerate((("old", "regression"), ("new", "feature")))
    ]
    (task / "task.json").write_text(
        json.dumps({"id": "cs-fixture", "title": "Tiny", "cases": cases})
    )
    for style in ("plain", "golfed"):
        folder = task / "variants/java" / style
        (folder / "starter").mkdir(parents=True)
        (folder / "starter/solution.java").write_text("class Solution {}\n")
        (folder / "variant.json").write_text(
            json.dumps(
                {
                    "task": "cs-fixture",
                    "language": "java",
                    "source": "solution.java",
                    "build": "test-only",
                    "run": "test-only",
                    "representation": style,
                }
            )
        )
    return Catalog(root)


def _registered(tmp_path: Path, catalog: Catalog) -> tuple[Plan, Path, Path]:
    plan = freeze(
        ExperimentConfig(
            name="test",
            models={
                "test": ModelConfig(
                    provider="responses", model="test", api_key_env="TEST_UNUSED_KEY"
                ),
            },
        ),
        catalog,
        "sha256:test",
    )
    plan_path = tmp_path / "plan.json"
    plan_path.write_text(plan.model_dump_json(indent=2) + "\n")
    occurred_at = datetime.fromtimestamp(plan_path.stat().st_mtime, UTC).isoformat()
    directory = tmp_path / "definition"
    archive = _archive_evidence(
        plan,
        catalog,
        directory,
        {
            "registration.json": json.dumps({"occurred_at": occurred_at}, sort_keys=True).encode(),
        },
    )
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    (directory / "nexus-plan.json").write_text(
        json.dumps(
            {
                "run_id": "langbench-" + digest[:24] + "-run",
                "evidence": archive.name,
                "digest": digest,
                "byte_size": archive.stat().st_size,
                "occurred_at": occurred_at,
            }
        )
    )
    return plan, plan_path, directory


def test_definition_binds_exact_catalog_and_archive_bytes(tmp_path: Path) -> None:
    catalog = _fixture(tmp_path)
    plan, plan_path, directory = _registered(tmp_path, catalog)
    bound = bind_definition(plan_path, plan, catalog, directory)
    assert bound.run_id.startswith("langbench-")
    assert bound.plan_sha256 == hashlib.sha256(plan_path.read_bytes()).hexdigest()
    archive = directory / "nexus-evidence.zip"
    archive.write_bytes(archive.read_bytes() + b"different")
    with pytest.raises(ValueError, match="archive digest"):
        bind_definition(plan_path, plan, catalog, directory)


def test_definition_rejects_a_rehashed_archive_with_wrong_specimen_bytes(tmp_path: Path) -> None:
    catalog = _fixture(tmp_path)
    plan, plan_path, directory = _registered(tmp_path, catalog)
    archive = directory / "nexus-evidence.zip"
    with zipfile.ZipFile(archive) as zipped:
        members = {name: zipped.read(name) for name in zipped.namelist()}
    name = next(name for name in members if name.endswith("/starter/solution.java"))
    members[name] += b"different"
    with zipfile.ZipFile(archive, "w") as zipped:
        for member, raw in members.items():
            zipped.writestr(member, raw)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    receipt = directory / "nexus-plan.json"
    body = json.loads(receipt.read_bytes())
    body.update(
        digest=digest, byte_size=archive.stat().st_size, run_id="langbench-" + digest[:24] + "-run"
    )
    receipt.write_text(json.dumps(body))
    with pytest.raises(ValueError, match="exact frozen plan, catalog and harness"):
        bind_definition(plan_path, plan, catalog, directory)


def _grade(last: str) -> Grade:
    command = CommandResult(status="exited", exit_code=0, stdout="", stderr="", seconds=0)
    return Grade(
        build=command,
        execution=command.model_copy(update={"stdout": f"0\n{last}\n"}),
        protocol_error=None,
        cases=(
            CaseResult(
                id="old",
                kind="regression",
                requirement="same",
                expected="0",
                actual="0",
                passed=True,
            ),
            CaseResult(
                id="new",
                kind="feature",
                requirement="same",
                expected="1",
                actual=last,
                passed=last == "1",
            ),
        ),
    )


def test_native_coverage_checks_both_representations_not_just_pass_flags(tmp_path: Path) -> None:
    catalog = _fixture(tmp_path)
    rows = tuple(
        FixtureValidation(variant=v.id, reference=_grade("1"), starter=_grade("0"))
        for v in catalog.variants()
    )
    evidence = VerificationEvidence(
        image="sha256:test", fixtures=rows, runtime_output_bytes=8192, program_seconds=10
    )
    assert verify_native(evidence, catalog, "sha256:test", 8192, 10) == 2
    drifted = rows[1].model_copy(update={"starter": _grade("changed")})
    with pytest.raises(ValueError, match="starter parity"):
        verify_native(
            evidence.model_copy(update={"fixtures": (rows[0], drifted)}),
            catalog,
            "sha256:test",
            8192,
            10,
        )
