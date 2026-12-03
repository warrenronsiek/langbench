# @feature reporting
# @spec docs/features/reporting.md
# @boundary V9 reuses frozen V8 scoring; labels/provenance must describe the new cohort.
from pathlib import Path
from typing import Any

import pytest

from langbench.catalog.store import Catalog
from langbench.experiments.plan import Plan
from scripts import integration_analysis, interaction_analysis


def test_v9_changes_only_cohort_identity_and_records_exact_reused_calculator(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    saved = {"purpose": "old cohort", "decision": "do-not-admit", "gates": {"x": False}}
    plan = Plan.model_construct()
    catalog = object.__new__(Catalog)

    def frozen(p: Plan, directory: Path, c: Catalog) -> dict[str, Any]:
        assert p is plan and directory is tmp_path and c is catalog
        return saved

    monkeypatch.setattr(integration_analysis, "analyze", frozen)
    result = interaction_analysis.analyze(plan, tmp_path, catalog)
    assert "V9" in result["purpose"] and result["decision"] == saved["decision"]
    assert result["gates"] == saved["gates"] and saved["purpose"] == "old cohort"
    assert result["shared_integration_analysis_sha256"] == interaction_analysis.FROZEN_CALCULATOR
    assert result["analysis_sha256"] == interaction_analysis.sha256(
        Path(interaction_analysis.__file__)
    )


def test_v9_rejects_shared_scoring_drift_before_analyzing_any_evidence(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(interaction_analysis, "sha256", lambda _: "0" * 64)

    def forbidden(*args: Any) -> dict[str, Any]:
        raise AssertionError("drifted scoring must never run")

    monkeypatch.setattr(integration_analysis, "analyze", forbidden)
    with pytest.raises(ValueError, match="frozen integration calculator drifted"):
        interaction_analysis.analyze(Plan.model_construct(), tmp_path, object.__new__(Catalog))
