# @feature history
# @spec docs/features/history.md
# @entrypoint prepare
# @boundary Validate saved native, registration, and historical evidence before packaging.
"""Prepare the study-level Nexus proposal; never execute programs or call Nexus."""

import argparse
import hashlib
import io
import json
import zipfile
from collections import Counter
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath
from typing import Any, cast

from pydantic import BaseModel, ConfigDict

from langbench.catalog.models import Record, Task
from langbench.catalog.store import Catalog
from langbench.execution.grading import Grade
from langbench.experiments.plan import Plan, harness_evidence_files, tree_digest, validate_plan
from langbench.history.nexus import PlanRegistration, VerificationEvidence, _NexusBundle

PROJECT = Path(__file__).resolve().parents[1]
HISTORY = "results/domain-cross-continuation-v1"
DEV = "results/domain-check-feedback-v1-development"
OLD_CATALOG = "catalogs/domain-cross-v1"
NEW_CATALOG = "catalogs/domain-check-feedback-v1"
JAVA_IMAGE = "sha256:f94e872acbe652168d2fa2a1fbf57f5432508534a50464d61e8efd0c4605555e"
BASELINE_SHA = "b86217d874b3ec1e037ea8790b0956e7f701c3850ed5efcdb2967b7ff589c903"
CS_PARITY_SHA = "78b6d98857af533d4eca2769e6ea67e5d70fd530c62a4a837d01ee0c07e79aa6"
HISTORICAL_ARCHIVE_SHA = "6990257627a4d596051011e0d875e14dc4d7686bd22831195e1a33f54331e328"
HISTORY_PINS = {
    "plan.json": "dbbdea2b93651d0eea042dcfdffb5d6824ffe34c9fd072ec6ed867000986e61b",
    "continuation.json": "073042f834d77df8292389fa6bd6e8b0b00519cdcbbea55b7786bc2b0f448781",
    "DRIVER-CLOSED.json": "2b850504b156abcf47bfe7cea6c515fe7edf588ceadaef8bff70bef91aaf9869",
    "reporting/final/report.json": (
        "207b68a185a6bbed5233c8159966acdec79a4b5231df2a35524872e2e47e7067"
    ),
    "reporting/final/attempts.json": (
        "a4b980a5455342c7130533ac42f04cfb73e4ecfcaac92a397e2bf9e84efd9c15"
    ),
    "reporting/final/source-lineage.json": (
        "5cbe2ccc4ff0ff670faed6b6652093535a750caf68cbf3674cbed962767b6516"
    ),
    "reporting/final/manifest.json": (
        "581493ebfa6cb7b963a048eec27ac63e4164e64fc1f1cbca62c05d88cd680055"
    ),
    "audit/scan-0001/primary-evidence-audit.json": (
        "a9da7ac575d11780970f519c25d98ece532993dd36a65e83a723e95d6863ab15"
    ),
    "audit/scan-0001/verification.json": (
        "14ee921c392cab27e1439e35d62eab2b32cea475a5430f3530d8bc1bd4895053"
    ),
    "completion/verification.json": (
        "c305f45c3ed216bcdbb213f92481656aa39cbb4425ba8bb311677eaacc6c4576"
    ),
    "completion/run-readback.json": (
        "a7a6124c4477749c88b107ec1de8a1b8873c1815fcda162457044cd07196657c"
    ),
}
PARENT_PLAN = "results/domain-cross-v2/plan.json"
PARENT_SHA = "e02abe51f3affe0ad1722ba3ece2da9d2f1157bfeef2a4141cbbe798fcfdd89a"
OLD_NATIVE = "results/domain-cross-v1/reference-validation.json"
OLD_NATIVE_SHA = "3915d1fb6b8f559a87a7a02d856cdb001e2996ff823e79f5965af183e50ce9a7"
OLD_PREREG = "results/domain-cross-v2/preregistration-verification.json"
OLD_PREREG_SHA = "8c449f575ca621c27b721e02f06e076c211e6636d0c64cf27d2ec23ead065d26"
ARM_COUNTS = {"legacy-raw": 1920, "java-raw": 480, "java-checked": 480}


def digest(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def pinned(path: Path, expected: str) -> bytes:
    content = path.read_bytes()
    require(digest(content) == expected, f"Held evidence digest differs: {path}")
    return content


def object_json(content: bytes) -> dict[str, Any]:
    value = json.loads(content)
    if not isinstance(value, dict):
        raise ValueError("Expected a JSON object")
    return cast(dict[str, Any], value)


def inventory(root: Path) -> dict[str, bytes]:
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in sorted(root.rglob("*"))
        if path.is_file() and "__pycache__" not in path.parts
    }


def archive_members(content: bytes) -> dict[str, bytes]:
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        names = archive.namelist()
        require(len(names) == len(set(names)), "Duplicate archive member")
        for name in names:
            path = PurePosixPath(name)
            require(
                bool(name)
                and not path.is_absolute()
                and ".." not in path.parts
                and "\\" not in name
                and name == path.as_posix(),
                "Unsafe archive member",
            )
        return {name: archive.read(name) for name in names}


class DefinitionBinding(Record):
    run_id: str
    plan_sha256: str
    plan_mtime_ns: int
    definition_sha256: str
    archive_sha256: str
    archive_bytes: int


class NativeBinding(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)
    catalog_digest: str
    image: str
    verification_sha256: str
    snapshot_sha256: str | None = None


def bind_definition(
    plan_path: Path, plan: Plan, catalog: Catalog, directory: Path
) -> DefinitionBinding:
    """Bind the existing native registration receipt and every definition ZIP member."""
    validate_plan(plan, catalog)
    plan_raw = plan_path.read_bytes()
    mtime = plan_path.stat().st_mtime_ns
    require(Plan.model_validate_json(plan_raw) == plan, "Frozen plan bytes differ")
    receipt_raw = (directory / "nexus-plan.json").read_bytes()
    receipt = PlanRegistration.model_validate_json(receipt_raw)
    require(receipt.evidence == "nexus-evidence.zip", "Unexpected definition archive member")
    content = (directory / receipt.evidence).read_bytes()
    require(
        digest(content) == receipt.digest and len(content) == receipt.byte_size,
        "Definition archive digest or size differs",
    )
    require(receipt.run_id == f"langbench-{receipt.digest[:24]}-run", "Definition run differs")
    occurred = datetime.fromisoformat(receipt.occurred_at)
    require(
        occurred == datetime.fromtimestamp(plan_path.stat().st_mtime, UTC),
        "Definition registration occurrence differs from frozen plan mtime",
    )
    actual = archive_members(content)
    expected = harness_evidence_files()
    expected.update({"tasks/" + name: raw for name, raw in inventory(catalog.root).items()})
    require(
        Plan.model_validate_json(actual.pop("plan.json")) == plan
        and object_json(actual.pop("registration.json")) == {"occurred_at": receipt.occurred_at}
        and actual == expected,
        "Definition archive does not contain the exact frozen plan, catalog and harness",
    )
    return DefinitionBinding(
        run_id=receipt.run_id,
        plan_sha256=digest(plan_raw),
        plan_mtime_ns=mtime,
        definition_sha256=digest(receipt_raw),
        archive_sha256=receipt.digest,
        archive_bytes=receipt.byte_size,
    )


def verified_grade(task: Task, grade: Grade) -> tuple[str, ...]:
    run = grade.execution
    if (
        grade.build.status != "exited"
        or grade.build.exit_code != 0
        or run is None
        or run.status != "exited"
        or run.exit_code != 0
        or grade.protocol_error is not None
    ):
        raise ValueError("Native fixture build/whole execution is not normal")
    lines = tuple(run.stdout.splitlines())
    require(len(lines) == len(task.cases) == len(grade.cases), "Native case population differs")
    for case, row, actual in zip(task.cases, grade.cases, lines, strict=True):
        require(
            (row.id, row.kind, row.requirement, row.expected, row.actual, row.passed)
            == (case.id, case.kind, case.requirement, case.stdout, actual, actual == case.stdout),
            "Native grade case bytes/verdict differ",
        )
    return lines


def verify_native(
    evidence: VerificationEvidence, catalog: Catalog, image: str, capture: int, seconds: float
) -> int:
    require(
        (evidence.image, evidence.runtime_output_bytes, evidence.program_seconds)
        == (image, capture, seconds),
        "Native verification image or execution limits differ",
    )
    expected = {variant.id: variant for variant in catalog.variants()}
    rows = {row.variant: row for row in evidence.fixtures}
    require(
        len(rows) == len(evidence.fixtures) and rows.keys() == expected.keys(),
        "Native verification variant population differs",
    )
    starters: dict[str, tuple[str, ...]] = {}
    for identifier, variant in expected.items():
        task = catalog.task(variant.task)
        row = rows[identifier]
        verified_grade(task, row.reference)
        lines = verified_grade(task, row.starter)
        require(row.valid, f"Native fixture invariant failed: {identifier}")
        require(
            starters.setdefault(task.id, lines) == lines, f"Native starter parity: {identifier}"
        )
    return len(rows)


@dataclass(frozen=True)
class Historical:
    plan: Plan
    artifact: str
    run: str
    members: dict[str, bytes]
    epochs: dict[str, int]


def historical() -> Historical:
    root = PROJECT / HISTORY
    files = {name: pinned(root / name, pin) for name, pin in HISTORY_PINS.items()}
    verified = object_json(files["completion/verification.json"])
    archived = pinned(root / "completion/downloaded-evidence.zip", HISTORICAL_ARCHIVE_SHA)
    members = archive_members(archived)
    run = verified["canonical_run_id"]
    lifecycle = object_json(files["completion/run-readback.json"])["record"]
    require(
        verified["passed"] is True
        and verified["lifecycle_state"] == "completed"
        and verified["downloaded_bytes_exact"] is True
        and verified["archive_sha256"] == HISTORICAL_ARCHIVE_SHA
        and verified["archive_bytes"] == len(archived)
        and verified["zip_member_sha256"] == {name: digest(raw) for name, raw in members.items()}
        and lifecycle["id"] == run
        and lifecycle["lifecycle"]["truncated"] is False
        and [(row["id"], row["state"]) for row in lifecycle["lifecycle"]["frontiers"]]
        == [(verified["lifecycle_id"], "completed")],
        "Historical completed publication proof differs",
    )
    audit = object_json(files["audit/scan-0001/primary-evidence-audit.json"])
    audit_receipt = object_json(files["audit/scan-0001/verification.json"])
    report = object_json(files["reporting/final/report.json"])
    lineage = object_json(files["reporting/final/source-lineage.json"])
    projected = json.loads(files["reporting/final/attempts.json"])
    epochs = dict(Counter(row["role"] for row in lineage["slots"]))
    require(
        epochs == {"retained": 443, "continued": 5, "fresh": 1472}
        and lineage["parent_plan_sha256"] == PARENT_SHA
        and lineage["child_plan_sha256"] == HISTORY_PINS["plan.json"]
        and len(projected) == 1920
        and {row["id"] for row in projected} == {row["row_id"] for row in lineage["slots"]}
        and report["totals"]["recorded"] == report["totals"]["scheduled"] == 1920
        and report["totals"]["pending"] == 0
        and audit["pending"] == 0
        and audit["canonical_run_id"] == run
        and audit["verified_archives"] == 1920
        and audit_receipt["passed"] is True
        and audit_receipt["projection_sha256"] == HISTORY_PINS["reporting/final/report.json"]
        and audit_receipt["report_sha256"]
        == HISTORY_PINS["audit/scan-0001/primary-evidence-audit.json"],
        "Historical population, source epochs or audit binding differs",
    )
    archive_files = {HISTORY + "/" + name: raw for name, raw in files.items()}
    parent = pinned(PROJECT / PARENT_PLAN, PARENT_SHA)
    for name, raw in {**archive_files, PARENT_PLAN: parent}.items():
        if "/completion/" not in name:
            require(members.get(name) == raw, "Historical local file differs from published ZIP")
    old_native = pinned(PROJECT / OLD_NATIVE, OLD_NATIVE_SHA)
    old_prereg = pinned(PROJECT / OLD_PREREG, OLD_PREREG_SHA)
    require(
        object_json(old_prereg)["zip_member_sha256"][OLD_NATIVE] == digest(old_native),
        "Original image native verification differs from historical preregistration",
    )
    archive_files.update({PARENT_PLAN: parent, OLD_NATIVE: old_native, OLD_PREREG: old_prereg})
    calculator = members["scripts/domain_analysis.py"]
    require(
        digest(calculator)
        == object_json(files["reporting/final/manifest.json"])["calculator_sha256"],
        "Historical calculator differs from the held reporting source",
    )
    archive_files["scripts/domain_analysis.py"] = calculator
    return Historical(
        Plan.model_validate_json(files["plan.json"]),
        verified["artifact_id"],
        run,
        archive_files,
        epochs,
    )


def validate_design(plans: dict[str, Plan], catalogs: dict[str, Catalog], old: Plan) -> None:
    require(plans.keys() == ARM_COUNTS.keys(), "Expected three exact new arms")
    legacy, java = catalogs["legacy-raw"], catalogs["java-raw"]
    old_files, new_files = inventory(legacy.root), inventory(java.root)
    require(
        all(new_files.get(name) == raw for name, raw in old_files.items()),
        "Original catalog bytes differ in expanded catalog",
    )
    legacy_ids = {v.id for v in legacy.variants()}
    java_ids = {v.id for v in java.variants() if v.language == "java"}
    require(
        len(legacy_ids) == 160
        and len(java_ids) == 40
        and {v.id for v in java.variants()} == legacy_ids | java_ids,
        "Legacy/Java variant populations differ",
    )
    require(catalogs["java-checked"].root == java.root, "Java arms use different catalogs")
    for variant in legacy.variants():
        require(
            inventory(legacy.directory(variant)) == inventory(java.directory(variant)),
            "Expanded catalog adds or changes original variant context",
        )
    for label, plan in plans.items():
        catalog = catalogs[label]
        validate_plan(plan, catalog)
        is_legacy = label == "legacy-raw"
        expected_ids = legacy_ids if is_legacy else java_ids
        wanted = {(v, m, rep) for v in expected_ids for m in old.config.models for rep in range(3)}
        observed = {(a.variant, a.model, a.repetition) for a in plan.attempts}
        require(
            len(plan.attempts) == ARM_COUNTS[label]
            and observed == wanted
            and plan.config.interaction == "workspace-edit"
            and plan.config.completion
            == ("compile-gated" if label == "java-checked" else "model-stop")
            and plan.config.models == old.config.models
            and plan.config.budget == old.config.budget
            and plan.config.repetitions == 3
            and plan.image == (old.image if is_legacy else JAVA_IMAGE)
            and (not is_legacy or plan.catalog_digest == old.catalog_digest),
            f"Frozen design differs: {label}",
        )
    require(
        plans["java-raw"].config.model_dump(exclude={"name", "completion"})
        == plans["java-checked"].config.model_dump(exclude={"name", "completion"}),
        "Matched Java arms differ beyond completion policy/name",
    )


def verify_cs_receipt(catalog: Catalog) -> bytes:
    raw = pinned(PROJECT / DEV / "cs-java-receipt.json", CS_PARITY_SHA)
    receipt = object_json(raw)
    files = {
        name: value
        for name, value in inventory(catalog.root).items()
        if name.startswith("cs-") and "/variants/java/" in name
    }
    require(
        receipt["image"] == JAVA_IMAGE
        and receipt["whole_java_streams"] == 40
        and receipt["all_builds_and_runs_exit0"] is True
        and len(files) == 80
        and receipt["generated_files"] == {name: digest(value) for name, value in files.items()},
        "CS Java parity source receipt differs",
    )
    return raw


def write_zip(path: Path, members: dict[str, bytes]) -> None:
    with path.open("xb") as stream, zipfile.ZipFile(stream, "w") as archive:
        for name, raw in sorted(members.items()):
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            archive.writestr(info, raw, compress_type=zipfile.ZIP_DEFLATED)


def json_bytes(value: Any) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def prepare(
    study_path: Path,
    output: Path,
    protocol: Path,
    calculator: Path,
    native_path: Path,
    binding_path: Path,
    occurred_at: str,
) -> dict[str, Any]:
    from scripts.domain_run import RuntimeLease
    from scripts.feedback_run import Study

    require(
        datetime.fromisoformat(occurred_at).tzinfo is not None,
        "Occurrence time must carry its timezone",
    )
    require(not output.exists(), "Refusing to overwrite a prepared package")
    study_raw = study_path.read_bytes()
    study = Study.model_validate_json(study_raw)
    require(study.spend_limit_usd == 10, "Original USD 10 admission guard changed")
    baseline = pinned(study.baseline, BASELINE_SHA)
    previous = historical()
    arms = {arm.label: arm for arm in study.arms}
    require(
        len(study.arms) == len(arms) == 3 and arms.keys() == ARM_COUNTS.keys(),
        "Expected three distinct arm labels",
    )
    require(
        len({arm.output.resolve() for arm in arms.values()}) == 3,
        "Arms must have separate output directories",
    )
    plans: dict[str, Plan] = {
        label: Plan.model_validate_json(arm.plan.read_bytes()) for label, arm in arms.items()
    }
    catalogs: dict[str, Catalog] = {label: Catalog(arm.catalog) for label, arm in arms.items()}
    require(
        catalogs["legacy-raw"].root == PROJECT / OLD_CATALOG
        and catalogs["java-raw"].root == PROJECT / NEW_CATALOG,
        "Unexpected study catalogs",
    )
    validate_design(plans, catalogs, previous.plan)
    require(
        all(plan.config.parallelism == study.parallelism for plan in plans.values()),
        "Global parallelism differs from frozen plan configuration",
    )
    native_raw, binding_raw = native_path.read_bytes(), binding_path.read_bytes()
    binding = NativeBinding.model_validate_json(binding_raw)
    java = plans["java-raw"]
    require(
        binding.catalog_digest == java.catalog_digest == tree_digest(catalogs["java-raw"].root)
        and binding.image == java.image
        and binding.verification_sha256 == digest(native_raw),
        "Native verification source-custody binding differs",
    )
    require(
        verify_native(
            VerificationEvidence.model_validate_json(native_raw),
            catalogs["java-raw"],
            java.image,
            java.config.budget.runtime_output_bytes,
            java.config.budget.program_seconds,
        )
        == 200,
        "Expected all 200 fixtures",
    )
    driver = (PROJECT / "scripts/feedback_run.py").read_bytes()
    monitor = (PROJECT / "scripts/domain_run.py").read_bytes()
    files = dict(previous.members)
    files.update(
        {
            "study.json": study_raw,
            "spend-baseline.json": baseline,
            "protocol.md": protocol.read_bytes(),
            "calculator.py": calculator.read_bytes(),
            "scripts/feedback_run.py": driver,
            "scripts/domain_run.py": monitor,
            "scripts/java_feedback_prereg.py": Path(__file__).read_bytes(),
            "native/verification.json": native_raw,
            "native/binding.json": binding_raw,
            "native/cs-java-receipt.json": verify_cs_receipt(catalogs["java-raw"]),
        }
    )
    if binding.snapshot_sha256 is not None:
        snapshot = pinned(
            binding_path.with_name("native-input-snapshot.json"), binding.snapshot_sha256
        )
        source = object_json(snapshot)
        require(
            source["catalog_digest"] == binding.catalog_digest and source["image"] == binding.image,
            "Native input snapshot differs",
        )
        files["native/input-snapshot.json"] = snapshot
    release: dict[str, Any] = {
        "passed": False,
        "study_sha256": digest(study_raw),
        "driver_sha256": digest(driver),
        "monitor_sha256": digest(monitor),
        "baseline_sha256": digest(baseline),
        "arms": {},
    }
    definitions: dict[str, Any] = {}
    for label, arm in arms.items():
        require(not any((arm.output / "attempts").glob("*")), "Arm already has attempt artifacts")
        directory = arm.output / "definition"
        plan = plans[label]
        definition = bind_definition(arm.plan, plan, catalogs[label], directory)
        runtime = arm.runtime.read_bytes()
        require(
            RuntimeLease.model_validate_json(runtime).image == plan.image,
            "Runtime receipt image differs",
        )
        files[f"arms/{label}/plan.json"] = pinned(arm.plan, definition.plan_sha256)
        files[f"arms/{label}/runtime.json"] = runtime
        files[f"arms/{label}/nexus-plan.json"] = pinned(
            directory / "nexus-plan.json", definition.definition_sha256
        )
        release["arms"][label] = {
            **definition.model_dump(exclude={"archive_sha256", "archive_bytes"}),
            "runtime_sha256": digest(runtime),
        }
        definitions[label] = {
            "run_id": definition.run_id,
            "archive_sha256": definition.archive_sha256,
            "archive_bytes": definition.archive_bytes,
            "catalog_digest": plan.catalog_digest,
            "harness_digest": plan.harness_digest,
            "image": plan.image,
            "scheduled": ARM_COUNTS[label],
        }
    require(
        len({item["run_id"] for item in definitions.values()}) == 3, "Arms reuse a definition run"
    )
    manifest: dict[str, Any] = {
        "occurred_at": occurred_at,
        "new_arms": definitions,
        "historical_checked": {
            "run_id": previous.run,
            "artifact_id": previous.artifact,
            "archive_sha256": HISTORICAL_ARCHIVE_SHA,
            "scheduled": 1920,
            "source_epochs": previous.epochs,
            "parent_plan_sha256": PARENT_SHA,
            "child_plan_sha256": HISTORY_PINS["plan.json"],
            "source_lineage_sha256": HISTORY_PINS["reporting/final/source-lineage.json"],
            "reruns": 0,
        },
        "population": {"new_scheduled": 2880, "historical_scheduled": 1920, "combined": 4800},
        "scope": {
            "java": "Matched workspace-edit tools; completion gate changes feedback/stop policy.",
            "legacy": (
                "Historical shell + gate versus new workspace-edit without gate; "
                "bundled, across source epochs."
            ),
            "cross_language_raw": "The Java and legacy arms use different pinned images.",
            "raw": "No completion-check feedback; final execution grading still builds.",
            "spend": (
                "Original key baseline and USD 10 shared admission guard; "
                "not an invoice or hard wallet cap."
            ),
        },
        "members": {
            name: {"sha256": digest(raw), "bytes": len(raw)} for name, raw in files.items()
        },
        "native_source_custody": "Caller-saved binding; no claim of external attestation.",
        "model_calls_by_preparation": 0,
        "regrades": 0,
        "nexus_mutations_by_preparation": 0,
    }
    output.mkdir(parents=True, exist_ok=False)
    evidence = output / "evidence.zip"
    files["manifest.json"] = json_bytes(manifest)
    write_zip(evidence, files)
    require(archive_members(evidence.read_bytes()) == files, "Prepared archive readback differs")
    bundle = _NexusBundle(
        evidence, "LangBench Java and completion-feedback preregistration", occurred_at, PROJECT
    )
    artifact = bundle.add(
        "study-evidence",
        {
            "kind": "artifact",
            "media_type": "application/zip",
            "digest": bundle.digest,
            "byte_size": len(bundle.content),
            "backings": [{"kind": "stored_blob", "digest": bundle.digest}],
        },
    )
    bundle.add(
        "study-motivation",
        {
            "kind": "change",
            "motivation": {
                "state": "recorded",
                "reason": "user_requirement",
                "provenance": "contemporaneous",
                "problem": (
                    "The held four-language study does not isolate compiler feedback "
                    "and does not include Java."
                ),
                "expected_behavior": (
                    "Freeze three fresh arms and retain 1920 historical checked observations "
                    "without rescoring."
                ),
                "rationale": (
                    "Compare matched Java completion policies and disclose the legacy "
                    "tool-plus-check contrast."
                ),
            },
            "evidence": [
                {"kind": "record", "id": identifier}
                for identifier in (
                    artifact,
                    previous.artifact,
                    *(item["run_id"] for item in definitions.values()),
                )
            ],
        },
    )
    release.update(preregistration_artifact_id=artifact, preregistration_digest=bundle.digest)
    for name, value in (
        ("manifest.json", manifest),
        ("release-template.json", release),
        ("records.json", {"format_version": 1, "records": bundle.records}),
    ):
        with (output / name).open("xb") as stream:
            stream.write(json_bytes(value))
    return {
        "prepared": True,
        "release_verified": False,
        "artifact_id": artifact,
        "archive_sha256": bundle.digest,
        "archive_bytes": len(bundle.content),
        "new_scheduled": 2880,
        "historical_scheduled": 1920,
        "combined": 4800,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--protocol", type=Path, required=True)
    parser.add_argument("--calculator", type=Path, required=True)
    parser.add_argument("--native-verification", type=Path, required=True)
    parser.add_argument("--native-verification-binding", type=Path, required=True)
    parser.add_argument("--occurred-at", required=True)
    args = parser.parse_args()
    print(
        json.dumps(
            prepare(
                args.study,
                args.output,
                args.protocol,
                args.calculator,
                args.native_verification,
                args.native_verification_binding,
                args.occurred_at,
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
