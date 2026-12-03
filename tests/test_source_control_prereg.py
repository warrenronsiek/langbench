# @feature history
# @spec docs/features/history.md
# @boundary Synthetic proofs and subprocess replies exercise admission without model or Nexus calls.
import json
import subprocess
from pathlib import Path

import pytest

from langbench.catalog.store import Catalog
from langbench.experiments.plan import _evidence_digest, freeze, harness_evidence_files, tree_digest
from scripts import source_control_prereg as prereg
from scripts.source_control_matrix import configurations
from scripts.source_control_run import Arm, Study, sha


def test_stale_canonical_proof_stops_before_freezing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    canonical = tmp_path / "canonical.json"
    canonical.write_text(json.dumps({"passed": False}))
    frozen = []
    monkeypatch.setattr(prereg, "freeze_matrix", lambda *_: frozen.append(True))
    with pytest.raises(ValueError, match="canonical"):
        prereg.prepare(
            catalog=Path("catalogs/source-control-v1"),
            output=tmp_path / "output",
            baseline=tmp_path / "baseline",
            runtime=tmp_path / "runtime",
            history=tmp_path / "history",
            native=tmp_path / "native",
            canonical=canonical,
            review=tmp_path / "review",
        )
    assert frozen == []


def test_pilot_selects_twenty_original_ids_across_all_model_arms(tmp_path: Path) -> None:
    catalog = Catalog(Path("catalogs/source-control-v1"))
    arms = []
    plans = {}
    for spec in configurations(catalog):
        plan = freeze(spec.config, catalog, "sha256:fixture")
        path = tmp_path / spec.label / "plan.json"
        path.parent.mkdir()
        path.write_text(plan.model_dump_json())
        arm = Arm(
            label=spec.label,
            population=spec.population,
            transport=spec.transport,
            plan=path,
            output=path.parent,
            definition=path.parent / "attempts/_definition/nexus-plan.json",
        )
        arms.append(arm)
        plans[spec.label] = plan
    study = Study(
        catalog=catalog.root,
        arms=tuple(arms),
        baseline=tmp_path / "baseline",
        runtime=tmp_path / "runtime",
    )
    selected = prereg.pilot_selection(study)
    all_attempts = {a.id: (label, a) for label, p in plans.items() for a in p.attempts}
    assert len(selected) == len(set(selected)) == 20
    assert set(selected) <= all_attempts.keys()
    actual = {(all_attempts[i][0], all_attempts[i][1].model) for i in selected}
    assert actual == {(label, model) for label, p in plans.items() for model in p.config.models}
    assert {all_attempts[i][1].variant.split("/")[1] for i in selected} == {
        "c",
        "java",
        "javascript",
        "python",
        "rust",
    }
    assert {all_attempts[i][1].domain for i in selected} == {"cs", "business"}


def test_prepare_preserves_spend_and_binds_all_inputs_before_publication(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    catalog = Path("catalogs/source-control-v1").resolve()
    digest = tree_digest(catalog)
    log = tmp_path / "canonical.log"
    log.write_text("synthetic successful canonical proof")
    canonical = tmp_path / "canonical.json"
    canonical.write_text(
        json.dumps(
            {
                "passed": True,
                "command": "./scripts/check.sh integration",
                "exit_code": 0,
                "log_path": str(log),
                "log_sha256": sha(log),
                "catalog_digest": digest,
                "harness_digest": _evidence_digest(harness_evidence_files()),
            }
        )
    )
    native = tmp_path / "native.json"
    native.write_text(
        json.dumps(
            {
                "passed": True,
                "catalog": str(catalog),
                "catalog_digest": digest,
                "image": "sha256:fixture",
                "existing_variants": 200,
                "no_implementation_variants": 100,
                "reference_cases_verified": 19500,
                "proofs": [{"path": str(log), "sha256": sha(log)}] * 3,
            }
        )
    )
    review = tmp_path / "review.json"
    review.write_text(
        json.dumps(
            {
                "passed": True,
                "download_exact": True,
                "record_ids": ["old-artifact", "old-change"],
                "artifact_sha256": "a" * 64,
            }
        )
    )
    baseline, runtime, history = (tmp_path / p for p in ("baseline", "runtime", "history"))
    baseline.write_text('{"key_usage_usd":"8.75"}')
    runtime.write_text('{"image":"sha256:fixture","lease_name":"test","lease_id":"test"}')
    history.write_bytes(b'{"prior_usage": "8.75"}\n')

    class FixtureRuntime:
        image = "sha256:fixture"

    monkeypatch.setattr("scripts.source_control_matrix.DockerSandbox", lambda _: FixtureRuntime())
    output = tmp_path / "study"
    prepared = prereg.prepare(
        catalog=catalog,
        output=output,
        baseline=baseline,
        runtime=runtime,
        history=history,
        native=native,
        canonical=canonical,
        review=review,
    )
    captured = prereg.Preparation.model_validate_json(prepared.read_bytes())
    study = Study.model_validate_json(captured.study.read())
    assert len(study.arms) == 8
    assert (output / "spend-snapshots.jsonl").read_bytes() == history.read_bytes()
    assert study.baseline.read_bytes() == baseline.read_bytes()
    assert not (output / "release.json").exists()
    assert len(json.loads((output / "pilot-selection.json").read_bytes())) == 20
    assert sum(len(json.loads(arm.plan.read_bytes())["attempts"]) for arm in study.arms) == 6000
    for binding in captured.inputs:
        binding.read()
    baseline.write_text('{"key_usage_usd":"0"}')
    with pytest.raises(ValueError, match="binding changed"):
        next(b for b in captured.inputs if b.path == baseline).read()


def test_download_accepts_empty_stdout_but_requires_exact_bytes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    source = tmp_path / "evidence.zip"
    source.write_bytes(b"exact archive")
    target = tmp_path / "download.zip"

    def download(command: list[str], **_: object) -> subprocess.CompletedProcess[str]:
        Path(command[-1]).write_bytes(source.read_bytes())
        return subprocess.CompletedProcess(command, 0, "", "")

    monkeypatch.setattr(subprocess, "run", download)
    prereg.verify_download(tmp_path, source, target)
    target.write_bytes(b"wrong bytes")
    with pytest.raises(ValueError, match="readback"):
        prereg.verify_download(tmp_path, source, target)
