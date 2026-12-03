# @feature experiments
# @spec docs/features/experiments.md
# @entrypoint load_continuation
# @boundary Sidecar JSON and selected archived audit fields decode into immutable typed references.
"""Retain actual observations across declared execution epochs without changing Plan identities."""

import builtins
import hashlib
import zipfile
from collections.abc import Mapping
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, JsonValue

from langbench.catalog.models import Record
from langbench.catalog.store import Catalog
from langbench.experiments.plan import Attempt, Plan, tree_digest, validate_plan
from langbench.experiments.restoration import (
    AttemptRestoration,
    RestorationFile,
    load_restoration,
)
from langbench.experiments.results import read_results
from langbench.experiments.runner import AttemptResult

Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]


class FileBinding(Record):
    path: Path
    sha256: Digest
    bytes: int = Field(ge=0)

    @classmethod
    def capture(cls, path: Path) -> "FileBinding":
        path = path.resolve()
        raw = path.read_bytes()
        return cls(path=path, sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw))

    def read(self) -> builtins.bytes:
        raw = self.path.read_bytes()
        if (
            not self.path.is_absolute()
            or len(raw) != self.bytes
            or hashlib.sha256(raw).hexdigest() != self.sha256
        ):
            raise ValueError("file byte/hash binding changed: " + str(self.path))
        return raw


class SlotOrigin(Record):
    child_attempt_id: str
    parent_attempt_id: str


class RetainedSlot(SlotOrigin):
    kind: Literal["retained"] = "retained"
    result: FileBinding
    archive: FileBinding


class ContinuedSlot(SlotOrigin):
    kind: Literal["continued"] = "continued"
    approval: FileBinding


class FreshSlot(SlotOrigin):
    kind: Literal["fresh"] = "fresh"


Slot = Annotated[RetainedSlot | ContinuedSlot | FreshSlot, Field(discriminator="kind")]


class ContinuationManifest(Record):
    schema_version: Literal[1] = 1
    parent_directory: Path
    parent_plan: FileBinding
    parent_definition: FileBinding
    parent_closure: FileBinding
    parent_audit: FileBinding
    child_plan: FileBinding
    slots: tuple[Slot, ...]

    @property
    def retained(self) -> tuple[RetainedSlot, ...]:
        return tuple(slot for slot in self.slots if isinstance(slot, RetainedSlot))

    @property
    def restorations(self) -> tuple[ContinuedSlot, ...]:
        return tuple(slot for slot in self.slots if isinstance(slot, ContinuedSlot))

    @property
    def fresh(self) -> tuple[FreshSlot, ...]:
        return tuple(slot for slot in self.slots if isinstance(slot, FreshSlot))


class ContinuationCounts(Record):
    scheduled: int
    retained: int
    continued: int
    fresh: int
    recorded: int
    pending: int


class ArchiveVerification(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)
    artifact_id: str
    sha256: Digest
    bytes: int = Field(ge=0)
    download_exact: Literal[True]
    crc_passed: Literal[True]


class AuditedObservation(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)
    attempt_id: str
    result_sha256: Digest
    source_sha256: str | None
    status: str
    audit_issues: tuple[JsonValue, ...]
    archive: ArchiveVerification


class ParentAudit(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)
    canonical_run_id: str
    plan_sha256: Digest
    scheduled_denominator: int
    recorded: int
    audited: int
    pending: int
    writers_closed: Literal[True]
    archive_verified_attempts: int
    audit_issues: tuple[JsonValue, ...]
    definition_download: ArchiveVerification
    observations: tuple[AuditedObservation, ...]


class ParentClosure(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)
    scheduled: int
    recorded: int
    pending: int
    all_invocations_closed: Literal[True]
    recorded_attempt_retries: Literal[0]
    plan_sha256: Digest
    partial_attempts: tuple[str, ...]


class RestorationApproval(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)
    approved: Literal[True]
    parent_attempt_id: str
    files: tuple[RestorationFile, ...]
    request_sha256: Digest
    trace_prefix_sha256: Digest


def _factor(attempt: Attempt) -> tuple[str, str, int]:
    return attempt.variant, attempt.model, attempt.repetition


def _compatible(parent: Plan, child: Plan) -> dict[tuple[str, str, int], Attempt]:
    if (
        parent.config.name == child.config.name
        or parent.config.model_dump(exclude={"name"}) != child.config.model_dump(exclude={"name"})
        or parent.image != child.image
        or parent.catalog_digest != child.catalog_digest
        or parent.harness_digest == child.harness_digest
    ):
        raise ValueError(
            "continuation configuration/budgets must match except name and source epoch"
        )
    old = {_factor(attempt): attempt for attempt in parent.attempts}
    new = {_factor(attempt): attempt for attempt in child.attempts}
    if (
        len(old) != len(parent.attempts)
        or len(new) != len(child.attempts)
        or set(old) != set(new)
        or tuple(map(_factor, parent.attempts)) != tuple(map(_factor, child.attempts))
        or any(old[key].id == new[key].id or old[key].domain != new[key].domain for key in old)
        or len({a.id for a in parent.attempts}) != len(parent.attempts)
        or len({a.id for a in child.attempts}) != len(child.attempts)
    ):
        raise ValueError("parent/child factor coverage or execution order differs")
    return old


def _verify_definition(binding: FileBinding, parent: Plan, catalog: Catalog) -> None:
    binding.read()
    with zipfile.ZipFile(binding.path) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)) or archive.testzip() is not None:
            raise ValueError("parent definition archive has duplicate members or bad CRC")
        if Plan.model_validate_json(archive.read("plan.json")) != parent:
            raise ValueError("parent definition plan binding differs")
        required = {"uv.lock", "pyproject.toml", "containers/Dockerfile"}
        source = {name for name in names if name.startswith("harness/") or name in required}
        if not required <= source or not any(name.startswith("harness/") for name in source):
            raise ValueError("parent definition lacks archived harness source")
        digest = hashlib.sha256()
        for name in sorted(source):
            digest.update(name.encode() + b"\0" + archive.read(name) + b"\0")
        if digest.hexdigest() != parent.harness_digest:
            raise ValueError("parent archived harness digest differs")
        catalog_files = {
            "tasks/" + str(path.relative_to(catalog.root)): path
            for path in catalog.root.rglob("*")
            if path.is_file() and "__pycache__" not in path.parts
        }
        if {name for name in names if name.startswith("tasks/")} != set(catalog_files):
            raise ValueError("parent archived catalog population differs")
        if any(archive.read(name) != path.read_bytes() for name, path in catalog_files.items()):
            raise ValueError("parent archived catalog bytes differ")


def _parent_results(
    manifest: ContinuationManifest,
) -> tuple[Plan, tuple[AttemptResult, ...], set[str]]:
    parent = Plan.model_validate_json(manifest.parent_plan.read())
    results = read_results(parent, manifest.parent_directory / "attempts")
    terminal = {result.attempt.id for result in results}
    planned = {a.id for a in parent.attempts}
    pending: set[str] = set()
    attempts = manifest.parent_directory / "attempts"
    for path in attempts.iterdir():
        if not path.is_dir() or path.name == "_definition":
            continue
        if path.name not in planned:
            raise ValueError("unplanned parent attempt directory requires inspection")
        if path.name not in terminal:
            if not (path / "pending-state.json").is_file():
                raise ValueError("unfinished parent attempt requires an explicit checkpoint")
            pending.add(path.name)
    return parent, results, pending


def _restore(
    manifest: ContinuationManifest, slot: ContinuedSlot, child: Plan
) -> AttemptRestoration:
    approval = RestorationApproval.model_validate_json(slot.approval.read())
    if approval.parent_attempt_id != slot.parent_attempt_id:
        raise ValueError("restoration approval parent attempt differs")
    selected = next(attempt for attempt in child.attempts if attempt.id == slot.child_attempt_id)
    restoration = load_restoration(
        manifest.parent_plan.path,
        manifest.parent_directory / "attempts" / slot.parent_attempt_id,
        child,
        selected,
        manifest.parent_plan.sha256,
        approval.files,
    )
    if (
        restoration.request_sha256 != approval.request_sha256
        or restoration.trace_prefix_sha256 != approval.trace_prefix_sha256
    ):
        raise ValueError("approved restoration request/prefix context differs")
    return restoration


def validate_continuation(
    manifest: ContinuationManifest, child_plan: Plan, catalog: Catalog
) -> None:
    if Plan.model_validate_json(manifest.child_plan.read()) != child_plan:
        raise ValueError("child plan file binding differs")
    parent, results, pending = _parent_results(manifest)
    old = _compatible(parent, child_plan)
    validate_plan(child_plan, catalog)
    if tree_digest(catalog.root) != parent.catalog_digest:
        raise ValueError("parent catalog digest differs")
    _verify_definition(manifest.parent_definition, parent, catalog)
    closure = ParentClosure.model_validate_json(manifest.parent_closure.read())
    audit = ParentAudit.model_validate_json(manifest.parent_audit.read())
    count = len(parent.attempts)
    definition = audit.definition_download
    if (
        (closure.scheduled, closure.recorded, closure.pending)
        != (count, len(results), count - len(results))
        or closure.plan_sha256 != manifest.parent_plan.sha256
        or set(closure.partial_attempts) != pending
        or (audit.scheduled_denominator, audit.recorded, audit.audited, audit.pending)
        != (count, len(results), len(results), count - len(results))
        or audit.archive_verified_attempts != len(results)
        or audit.plan_sha256 != manifest.parent_plan.sha256
        or audit.audit_issues
        or definition.sha256 != manifest.parent_definition.sha256
        or definition.bytes != manifest.parent_definition.bytes
        or definition.artifact_id != "langbench-" + definition.sha256[:24] + "-evidence"
        or audit.canonical_run_id != "langbench-" + definition.sha256[:24] + "-run"
    ):
        raise ValueError("closed parent audit/definition/count bindings differ")
    if tuple(s.child_attempt_id for s in manifest.slots) != tuple(
        a.id for a in child_plan.attempts
    ):
        raise ValueError("duplicate or missing slot coverage/order")
    for slot, attempt in zip(manifest.slots, child_plan.attempts, strict=True):
        if slot.parent_attempt_id != old[_factor(attempt)].id:
            raise ValueError("slot factor lineage differs")
    if {s.parent_attempt_id for s in manifest.retained} != {r.attempt.id for r in results}:
        raise ValueError("every terminal parent result must be retained, regardless of outcome")
    if {s.parent_attempt_id for s in manifest.restorations} != pending:
        raise ValueError("every unfinished checkpoint requires an approved restoration")
    audited = {row.attempt_id: row for row in audit.observations}
    if len(audited) != len(audit.observations) or set(audited) != {r.attempt.id for r in results}:
        raise ValueError("duplicate or missing audited parent observations")
    by_id = {result.attempt.id: result for result in results}
    for slot in manifest.retained:
        result = by_id[slot.parent_attempt_id]
        directory = manifest.parent_directory / "attempts" / slot.parent_attempt_id
        if (
            slot.result.path != (directory / "result.json").resolve()
            or slot.archive.path != (directory / "nexus-evidence.zip").resolve()
        ):
            raise ValueError("retained observation path differs from actual parent ID")
        slot.result.read()
        slot.archive.read()
        observed = audited[slot.parent_attempt_id]
        if (
            observed.audit_issues
            or observed.result_sha256 != slot.result.sha256
            or observed.source_sha256 != result.source_digest
            or observed.status != result.status
            or observed.archive.sha256 != slot.archive.sha256
            or observed.archive.bytes != slot.archive.bytes
            or observed.archive.artifact_id != "langbench-" + slot.archive.sha256[:24] + "-evidence"
        ):
            raise ValueError("retained result/archive binding differs from independent audit")
        with zipfile.ZipFile(slot.archive.path) as archive:
            for name in archive.namelist():
                if name.startswith("attempt/"):
                    relative = Path(name.removeprefix("attempt/"))
                    if (
                        relative.is_absolute()
                        or ".." in relative.parts
                        or archive.read(name) != (directory / relative).read_bytes()
                    ):
                        raise ValueError(
                            "retained local evidence differs from audited archive bytes"
                        )
    for slot in manifest.restorations:
        _restore(manifest, slot, child_plan)


def build_continuation(
    parent_directory: Path,
    child_plan_path: Path,
    catalog: Catalog,
    parent_audit_path: Path,
    restoration_approvals: Mapping[str, Path],
) -> ContinuationManifest:
    parent_directory = parent_directory.resolve()
    parent = Plan.model_validate_json((parent_directory / "plan.json").read_text())
    child = Plan.model_validate_json(child_plan_path.read_text())
    old = _compatible(parent, child)
    results = read_results(parent, parent_directory / "attempts")
    terminal = {result.attempt.id for result in results}
    if terminal & restoration_approvals.keys():
        raise ValueError("a terminal result cannot receive a restoration or semantic retry")
    slots: list[Slot] = []
    for attempt in child.attempts:
        previous = old[_factor(attempt)]
        directory = parent_directory / "attempts" / previous.id
        if previous.id in terminal:
            slots.append(
                RetainedSlot(
                    child_attempt_id=attempt.id,
                    parent_attempt_id=previous.id,
                    result=FileBinding.capture(directory / "result.json"),
                    archive=FileBinding.capture(directory / "nexus-evidence.zip"),
                )
            )
        elif previous.id in restoration_approvals:
            slots.append(
                ContinuedSlot(
                    child_attempt_id=attempt.id,
                    parent_attempt_id=previous.id,
                    approval=FileBinding.capture(restoration_approvals[previous.id]),
                )
            )
        else:
            slots.append(FreshSlot(child_attempt_id=attempt.id, parent_attempt_id=previous.id))
    if set(restoration_approvals) != {
        slot.parent_attempt_id for slot in slots if isinstance(slot, ContinuedSlot)
    }:
        raise ValueError("unknown restoration approval does not identify a parent factor")
    manifest = ContinuationManifest(
        parent_directory=parent_directory,
        parent_plan=FileBinding.capture(parent_directory / "plan.json"),
        parent_definition=FileBinding.capture(parent_directory / "definition/nexus-evidence.zip"),
        parent_closure=FileBinding.capture(parent_directory / "DRIVER-CLOSED.json"),
        parent_audit=FileBinding.capture(parent_audit_path),
        child_plan=FileBinding.capture(child_plan_path),
        slots=tuple(slots),
    )
    validate_continuation(manifest, child, catalog)
    return manifest


def load_continuation(path: Path, child_plan: Plan, catalog: Catalog) -> ContinuationManifest:
    manifest = ContinuationManifest.model_validate_json(path.read_text())
    validate_continuation(manifest, child_plan, catalog)
    return manifest


def retained_results(manifest: ContinuationManifest) -> tuple[AttemptResult, ...]:
    parent, results, _ = _parent_results(manifest)
    expected = {slot.parent_attempt_id for slot in manifest.retained}
    if {result.attempt.id for result in results} != expected:
        raise ValueError("every retained parent observation must remain present")
    for slot in manifest.retained:
        slot.result.read()
    return results


def _new_results(
    manifest: ContinuationManifest, child: Plan, destination: Path
) -> tuple[AttemptResult, ...]:
    results = read_results(child, destination)
    retained = {slot.child_attempt_id for slot in manifest.retained}
    if any(result.attempt.id in retained for result in results):
        raise ValueError("a retained logical slot must never receive a new execution")
    return results


def pending_continuation(
    manifest: ContinuationManifest,
    child_plan: Plan,
    destination: Path,
    existing: Literal["reject", "resume"],
) -> tuple[Attempt, ...]:
    results = _new_results(manifest, child_plan, destination)
    recorded = {result.attempt.id for result in results}
    retained = {slot.child_attempt_id for slot in manifest.retained}
    planned = {a.id for a in child_plan.attempts}
    if destination.exists():
        for path in destination.iterdir():
            if not path.is_dir() or path.name == "_definition":
                continue
            if path.name not in planned or path.name in retained:
                raise ValueError("unexpected or retained attempt directory requires inspection")
            if existing == "reject":
                raise ValueError("attempt output already exists; select --existing resume")
            if path.name not in recorded:
                raise ValueError("incomplete child attempt requires inspection; no automatic retry")
    return tuple(a for a in child_plan.attempts if a.id not in retained | recorded)


def restoration_starts(
    manifest: ContinuationManifest,
    selected_attempts: tuple[Attempt, ...],
) -> dict[str, AttemptRestoration]:
    child = Plan.model_validate_json(manifest.child_plan.read())
    if any(attempt not in child.attempts for attempt in selected_attempts):
        raise ValueError("selected restoration attempt is not in the child plan")
    selected = {attempt.id for attempt in selected_attempts}
    if len(selected) != len(selected_attempts):
        raise ValueError("duplicate selected execution attempt")
    if selected & {slot.child_attempt_id for slot in manifest.retained}:
        raise ValueError("retained observations cannot be selected for new execution")
    return {
        slot.child_attempt_id: _restore(manifest, slot, child)
        for slot in manifest.restorations
        if slot.child_attempt_id in selected
    }


def logical_counts(
    manifest: ContinuationManifest, child_plan: Plan, destination: Path
) -> ContinuationCounts:
    recorded = len(manifest.retained) + len(_new_results(manifest, child_plan, destination))
    return ContinuationCounts(
        scheduled=len(child_plan.attempts),
        retained=len(manifest.retained),
        continued=len(manifest.restorations),
        fresh=len(manifest.fresh),
        recorded=recorded,
        pending=len(child_plan.attempts) - recorded,
    )
