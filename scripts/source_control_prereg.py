# @feature history
# @spec docs/features/history.md
# @entrypoint prepare
# @entrypoint publish
# @boundary Validation receipts and Nexus replies are decoded before release; no model calls occur.
"""Prepare the validated source-control study, then preregister and verify its release."""

import argparse
import hashlib
import json
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from pydantic import BaseModel, JsonValue, TypeAdapter

from langbench.catalog.models import Record
from langbench.catalog.store import Catalog
from langbench.cli import _save_new
from langbench.experiments.continuation import FileBinding
from langbench.experiments.plan import (
    Plan,
    _evidence_digest,
    harness_evidence_files,
    tree_digest,
    validate_plan,
)
from langbench.history.nexus import PlanRegistration, _command, _NexusBundle, register_plan
from scripts.domain_run import Baseline, RuntimeLease
from scripts.source_control_matrix import PRIOR
from scripts.source_control_matrix import prepare as freeze_matrix
from scripts.source_control_run import ArmRelease, Release, Study, load_release, sha

PROJECT = Path(__file__).resolve().parents[1]
OBJECT = TypeAdapter(dict[str, JsonValue])


class ProofFile(BaseModel):
    path: Path
    sha256: str


class NativeProof(BaseModel):
    passed: Literal[True]
    catalog: Path
    catalog_digest: str
    image: str
    existing_variants: Literal[200]
    no_implementation_variants: Literal[100]
    reference_cases_verified: Literal[19500]
    proofs: tuple[ProofFile, ...]


class CanonicalProof(BaseModel):
    passed: Literal[True]
    command: Literal["./scripts/check.sh integration"]
    exit_code: Literal[0]
    log_path: Path
    log_sha256: str
    harness_digest: str
    catalog_digest: str


class ReviewProof(BaseModel):
    passed: Literal[True]
    download_exact: Literal[True]
    record_ids: tuple[str, str]
    artifact_sha256: str


class Preparation(Record):
    occurred_at: str
    study: FileBinding
    inputs: tuple[FileBinding, ...]
    parent_records: tuple[str, ...]
    parent_artifact_sha256: str


class CapturedRecord(BaseModel):
    id: str
    body: dict[str, JsonValue]


class CapturedReply(BaseModel):
    record: CapturedRecord


def pilot_selection(study: Study) -> tuple[str, ...]:
    """Choose one existing identity per model/arm, spread over source, language and domain."""
    selected: list[str] = []
    languages = ("python", "javascript", "rust", "c", "java")
    for arm in study.arms:
        plan = Plan.model_validate_json(arm.plan.read_bytes())
        for model in sorted(plan.config.models):
            index = len(selected)
            language = languages[index % len(languages)]
            condition = (
                ("plain", "golfed")[index % 2]
                if arm.population == "cs-existing"
                else "no-implementation"
            )
            domain = "cs" if arm.population == "cs-existing" else ("cs", "business")[index % 2]
            selected.append(
                next(
                    a.id
                    for a in plan.attempts
                    if a.model == model
                    and a.variant.split("/")[1:] == [language, condition]
                    and a.domain == domain
                )
            )
    if len(selected) != len(set(selected)) or len(selected) != 20:
        raise ValueError("Pilot must select twenty distinct original model/arm identities")
    return tuple(selected)


def prepare(
    *,
    catalog: Path,
    output: Path,
    baseline: Path,
    runtime: Path,
    history: Path,
    native: Path,
    canonical: Path,
    review: Path,
) -> Path:
    """Validate existing proofs before freezing; preserve inherited spend bytes unchanged."""
    if not OBJECT.validate_json(canonical.read_bytes()).get("passed"):
        raise ValueError("A passing canonical proof is required before freezing")
    checked = CanonicalProof.model_validate_json(canonical.read_bytes())
    native_proof = NativeProof.model_validate_json(native.read_bytes())
    parent = ReviewProof.model_validate_json(review.read_bytes())
    lease = RuntimeLease.model_validate_json(runtime.read_bytes())
    Baseline.model_validate_json(baseline.read_bytes())
    root, output = catalog.resolve(), output.resolve()
    digest = tree_digest(root)
    if (
        checked.harness_digest != _evidence_digest(harness_evidence_files())
        or checked.catalog_digest != digest
        or native_proof.catalog_digest != digest
        or native_proof.catalog.resolve() != root
        or native_proof.image != lease.image
        or sha(checked.log_path) != checked.log_sha256
        or len(native_proof.proofs) != 3
        or any(sha(p.path) != p.sha256 for p in native_proof.proofs)
    ):
        raise ValueError("Canonical or native validation does not bind the current inputs")
    if any(
        (output / name).exists()
        for name in (
            "preparation.json",
            "study.json",
            "study-template.json",
            "release.json",
            "spend-baseline.json",
            "runtime.json",
            "spend-snapshots.jsonl",
            "pilot-selection.json",
        )
    ):
        raise ValueError("Study output already contains preparation state")
    preserved = {
        "spend-baseline.json": baseline.read_bytes(),
        "runtime.json": runtime.read_bytes(),
        "spend-snapshots.jsonl": history.read_bytes(),
    }
    if not preserved["spend-snapshots.jsonl"]:
        raise ValueError("Inherited spending history must not be empty")
    template = freeze_matrix(root, lease.image, output)
    data = OBJECT.validate_json(template.read_bytes())
    study = Study.model_validate(
        {
            **data,
            "baseline": output / "spend-baseline.json",
            "runtime": output / "runtime.json",
        }
    )
    for name, raw in preserved.items():
        (output / name).write_bytes(raw)
    study_path = output / "study.json"
    _save_new(study_path, study.model_dump_json(indent=2))
    _save_new(output / "pilot-selection.json", json.dumps(pilot_selection(study), indent=2))
    inputs = {
        baseline,
        runtime,
        history,
        native,
        canonical,
        review,
        checked.log_path,
        *(p.path for p in native_proof.proofs),
        PROJECT / "docs/source-control-v1.md",
        root / "private-case-replacements.json",
        root / "no-implementation-provenance.json",
        *PRIOR.values(),
        *(
            PROJECT / "scripts" / name
            for name in (
                "source_control_prereg.py",
                "source_control_matrix.py",
                "source_control_run.py",
                "source_control_analysis.py",
                "source_control_catalog.py",
                "domain_run.py",
                "feedback_run.py",
            )
        ),
        output / "pilot-selection.json",
        template,
        study_path,
        *(arm.plan for arm in study.arms),
        *(arm.plan.with_name("config.toml") for arm in study.arms),
        *(output / name for name in preserved),
    }
    preparation = Preparation(
        occurred_at=datetime.now(UTC).isoformat(),
        study=FileBinding.capture(study_path),
        inputs=tuple(FileBinding.capture(p) for p in sorted(inputs)),
        parent_records=parent.record_ids,
        parent_artifact_sha256=parent.artifact_sha256,
    )
    destination = output / "preparation.json"
    _save_new(destination, preparation.model_dump_json(indent=2))
    return destination


def verify_download(project: Path, evidence: Path, destination: Path) -> None:
    """The native download CLI succeeds with empty stdout; compare the actual saved bytes."""
    if not destination.exists():
        subprocess.run(
            ["nexus", "eval", "download", sha(evidence), str(destination.resolve())],
            cwd=project,
            capture_output=True,
            text=True,
            timeout=60,
            check=True,
        )
    if destination.read_bytes() != evidence.read_bytes():
        raise ValueError("Nexus archive readback differs from the exact local bytes")


def _read_record(project: Path, identifier: str, destination: Path) -> CapturedRecord:
    raw = _command(project, ["get", identifier])
    record = CapturedReply.model_validate_json(raw).record
    if record.id != identifier:
        raise ValueError("Nexus returned another record identity")
    destination.write_text(raw)
    return record


def _contains(expected: JsonValue, actual: JsonValue) -> bool:
    if isinstance(expected, dict):
        return isinstance(actual, dict) and all(
            key in actual and _contains(value, actual[key]) for key, value in expected.items()
        )
    if isinstance(expected, list):
        return (
            isinstance(actual, list)
            and len(expected) == len(actual)
            and all(_contains(a, b) for a, b in zip(expected, actual, strict=True))
        )
    return expected == actual


def publish(preparation_path: Path, project: Path) -> Path:
    """Register and read back eight exact definitions before releasing any implementation call."""
    preparation = Preparation.model_validate_json(preparation_path.read_bytes())
    study = Study.model_validate_json(preparation.study.read())
    for binding in preparation.inputs:
        binding.read()
    output, catalog = preparation_path.resolve().parent, Catalog(study.catalog)
    destination = output / "preregistration"
    destination.mkdir(exist_ok=True)
    definitions = {}
    for arm in study.arms:
        plan = Plan.model_validate_json(arm.plan.read_bytes())
        validate_plan(plan, catalog)
        if not arm.definition.exists():
            register_plan(plan, catalog, project, arm.definition.parent, preparation.occurred_at)
        registered = PlanRegistration.model_validate_json(arm.definition.read_bytes())
        evidence = arm.definition.parent / registered.evidence
        with ZipFile(evidence) as archive:
            exact_plan = Plan.model_validate_json(archive.read("plan.json"))
        if (
            exact_plan != plan
            or registered.digest != sha(evidence)
            or registered.byte_size != evidence.stat().st_size
            or registered.run_id != f"langbench-{registered.digest[:24]}-run"
            or registered.occurred_at != preparation.occurred_at
        ):
            raise ValueError("Registered definition does not bind this exact study")
        artifact_id = f"langbench-{registered.digest[:24]}-evidence"
        artifact_record = _read_record(
            project, artifact_id, destination / f"{arm.label}-artifact.json"
        )
        run = _read_record(project, registered.run_id, destination / f"{arm.label}-run.json")
        if (
            artifact_record.body.get("kind") != "artifact"
            or artifact_record.body.get("digest") != registered.digest
            or artifact_record.body.get("byte_size") != registered.byte_size
            or run.body.get("kind") != "run"
            or run.body.get("state") != "planned"
        ):
            raise ValueError("Registered planned run or artifact readback differs")
        verify_download(project, evidence, destination / f"{arm.label}-download.zip")
        definitions[arm.label] = registered
    parents = [
        _read_record(project, identifier, destination / f"parent-{index}.json")
        for index, identifier in enumerate(preparation.parent_records)
    ]
    if {p.body.get("kind") for p in parents} != {"artifact", "change"} or not any(
        p.body.get("digest") == preparation.parent_artifact_sha256 for p in parents
    ):
        raise ValueError("Prior leakage-review records differ from the verified parent")
    ledger = (output / "spend-snapshots.jsonl").read_bytes()
    release = Release(
        passed=True,
        study_sha256=sha(preparation.study.path),
        controller_sha256=sha(PROJECT / "scripts/source_control_run.py"),
        matrix_sha256=sha(PROJECT / "scripts/source_control_matrix.py"),
        analysis_sha256=sha(PROJECT / "scripts/source_control_analysis.py"),
        monitor_sha256=sha(PROJECT / "scripts/domain_run.py"),
        guard_sha256=sha(PROJECT / "scripts/feedback_run.py"),
        baseline_sha256=sha(study.baseline),
        runtime_sha256=sha(study.runtime),
        spend_prefix_bytes=len(ledger),
        spend_prefix_sha256=hashlib.sha256(ledger).hexdigest(),
        arms={
            a.label: ArmRelease(plan_sha256=sha(a.plan), definition_sha256=sha(a.definition))
            for a in study.arms
        },
    )
    release_bytes = release.model_dump_json(indent=2).encode()
    archive_path = destination / "evidence.zip"
    with ZipFile(archive_path, "w", compression=ZIP_DEFLATED) as archive:
        materials = {
            "preparation.json": preparation_path.read_bytes(),
            "release.json": release_bytes,
            **{f"inputs/{i:03}-{b.path.name}": b.read() for i, b in enumerate(preparation.inputs)},
            **{f"definitions/{a.label}.json": a.definition.read_bytes() for a in study.arms},
        }
        for name, raw in sorted(materials.items()):
            info = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            archive.writestr(info, raw)
    bundle = _NexusBundle(
        archive_path, "Source-control study preregistration", preparation.occurred_at, project
    )
    artifact = bundle.add(
        "source-control-prereg-evidence",
        {
            "kind": "artifact",
            "media_type": "application/zip",
            "digest": bundle.digest,
            "byte_size": len(bundle.content),
            "backings": [{"kind": "stored_blob", "digest": bundle.digest}],
        },
    )
    bundle.add(
        "source-control-prereg-change",
        {
            "kind": "change",
            "motivation": {
                "state": "recorded",
                "reason": "user_requirement",
                "provenance": "contemporaneous",
                "problem": (
                    "Public CS examples overlapped grading fixtures; detailed policy may make "
                    "existing implementation optional."
                ),
                "expected_behavior": (
                    "Run the corrected CS population and no-implementation control under "
                    "frozen matched instruments."
                ),
                "rationale": (
                    "Preserve prior grades and review; preregister all 6000 fresh identities "
                    "and an original-ID 20-attempt operational pilot."
                ),
            },
            "evidence": [
                {"kind": "record", "id": identifier}
                for identifier in (
                    artifact,
                    *preparation.parent_records,
                    *(d.run_id for d in definitions.values()),
                )
            ],
        },
    )
    records_path = destination / "records.json"
    records_path.write_text(json.dumps({"format_version": 1, "records": bundle.records}, indent=2))
    bundle.record()
    verify_download(project, archive_path, destination / "downloaded-evidence.zip")
    for index, expected in enumerate(bundle.records):
        actual = _read_record(project, str(expected["id"]), destination / f"record-{index}.json")
        if not _contains(expected["body"], actual.body):
            raise ValueError("Preregistration record readback differs")
    candidate_path = destination / "release-candidate.json"
    candidate_path.write_bytes(release_bytes)
    load_release(preparation.study.path, candidate_path, output)
    release_path = output / "release.json"
    if release_path.exists() and release_path.read_bytes() != release_bytes:
        raise ValueError("Existing release differs")
    release_path.write_bytes(release_bytes)
    (destination / "verification.json").write_text(
        json.dumps(
            {
                "passed": True,
                "download_exact": True,
                "artifact_sha256": bundle.digest,
                "artifact_bytes": len(bundle.content),
                "records_sha256": sha(records_path),
                "record_ids": [r["id"] for r in bundle.records],
                "planned_run_ids": [d.run_id for d in definitions.values()],
                "release_sha256": sha(release_path),
                "model_program_calls": 0,
            },
            indent=2,
        )
    )
    return release_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="operation", required=True)
    preparation = commands.add_parser("prepare")
    for name in (
        "catalog",
        "output",
        "baseline",
        "runtime",
        "history",
        "native",
        "canonical",
        "review",
    ):
        preparation.add_argument("--" + name, type=Path, required=True)
    publication = commands.add_parser("publish")
    publication.add_argument("--preparation", type=Path, required=True)
    publication.add_argument("--project", type=Path, default=PROJECT)
    args = parser.parse_args()
    if args.operation == "prepare":
        print(prepare(**{name: value for name, value in vars(args).items() if name != "operation"}))
    else:
        print(publish(args.preparation, args.project))


if __name__ == "__main__":
    main()
