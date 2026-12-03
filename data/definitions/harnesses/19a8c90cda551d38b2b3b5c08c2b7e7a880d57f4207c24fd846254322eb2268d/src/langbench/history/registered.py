# @feature history
# @spec docs/features/history.md
# @entrypoint publish_registered_attempt
# @boundary Nexus definition receipts bind shared immutable ZIP bytes by digest.
"""Archive an observation once, linking its already registered exact definitions."""

import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from langbench.catalog.store import Catalog
from langbench.experiments.plan import Plan
from langbench.history.nexus import (
    PlanRegistration,
    _attempt_files,
    _attempt_publication,
    _checked_attempt,
    _publish,
)


def publish_registered_attempt(plan: Plan, directory: Path, catalog: Catalog, project: Path) -> str:
    """Publish exact attempt evidence without duplicating the registered source catalog."""
    result = _checked_attempt(plan, directory, catalog)
    definition = directory.parent / "_definition"
    receipt = PlanRegistration.model_validate_json((definition / "nexus-plan.json").read_bytes())
    if receipt.evidence != "nexus-evidence.zip":
        raise ValueError("Registered definition archive filename differs")
    shared = definition / receipt.evidence
    content = shared.read_bytes()
    if (
        hashlib.sha256(content).hexdigest() != receipt.digest
        or len(content) != receipt.byte_size
        or receipt.run_id != f"langbench-{receipt.digest[:24]}-run"
    ):
        raise ValueError("Registered definition bytes or run identity differ")
    with ZipFile(shared) as packed:
        if Plan.model_validate_json(packed.read("plan.json")) != plan:
            raise ValueError("Registered definition belongs to another plan")
    artifact = f"langbench-{receipt.digest[:24]}-evidence"
    files = _attempt_files(directory)
    files["definition.json"] = json.dumps(
        {**receipt.model_dump(mode="json"), "artifact_id": artifact},
        sort_keys=True,
        indent=2,
    ).encode()
    evidence = directory / "nexus-evidence.zip"
    with ZipFile(evidence, "w", compression=ZIP_DEFLATED) as packed:
        for name, data in sorted(files.items()):
            info = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            packed.writestr(info, data)
    return _publish(evidence, _attempt_publication(plan, result, (artifact,)), project)
