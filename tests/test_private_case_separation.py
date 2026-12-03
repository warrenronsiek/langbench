# @feature catalog
# @feature execution
# @spec docs/features/catalog.md
# @spec docs/features/execution.md
# @boundary Authored public examples and evaluator-only cases stay on separate sides.
from pathlib import Path

import pytest

from langbench.catalog.separation import validate_private_case_separation
from langbench.catalog.store import Catalog


def test_new_source_control_catalog_has_no_public_input_in_private_cases() -> None:
    result = validate_private_case_separation(Catalog(Path("catalogs/source-control-v1")))
    assert result.tasks == 20
    assert result.private_cases == 1300
    assert result.public_examples == 40


def test_guard_rejects_public_input_even_when_expected_output_differs(tmp_path: Path) -> None:
    import json

    task = tmp_path / "fixture"
    variant = task / "variants/python/plain"
    variant.mkdir(parents=True)
    (task / "task.json").write_text(
        json.dumps(
            {
                "id": "fixture",
                "title": "Fixture",
                "domain": "cs",
                "cases": [
                    {
                        "id": "secret",
                        "kind": "feature",
                        "requirement": "change",
                        "stdin": "2  7",
                        "stdout": "wrong",
                    }
                ],
            }
        )
    )
    (task / "contract.md").write_text("Visible example: `2 7` => `9`\n")
    (variant / "variant.json").write_text(
        json.dumps(
            {
                "task": "fixture",
                "language": "python",
                "representation": "plain",
                "source": "solution.py",
                "build": "true",
                "run": "python3 runner.py",
            }
        )
    )
    with pytest.raises(ValueError, match="fixture/secret"):
        validate_private_case_separation(Catalog(tmp_path))


def test_secret_replacements_preserve_metadata_and_existing_public_files() -> None:
    import json

    parent = Path("catalogs/domain-check-feedback-v1")
    revised = Path("catalogs/source-control-v1")
    manifest = json.loads((revised / "private-case-replacements.json").read_bytes())
    changes = {(entry["task"], entry["case_id"]): entry for entry in manifest["changes"]}
    assert len(changes) == 21
    for previous_file in parent.rglob("*"):
        if not previous_file.is_file() or "__pycache__" in previous_file.parts:
            continue
        relative = previous_file.relative_to(parent)
        current_file = revised / relative
        if previous_file.name != "task.json" or not relative.parts[0].startswith("cs-"):
            assert current_file.read_bytes() == previous_file.read_bytes(), relative
            continue
        previous = json.loads(previous_file.read_bytes())
        current = json.loads(current_file.read_bytes())
        assert len(current["cases"]) == len(previous["cases"]) == 65
        assert {key: value for key, value in current.items() if key != "cases"} == {
            key: value for key, value in previous.items() if key != "cases"
        }
        for old, new in zip(previous["cases"], current["cases"], strict=True):
            entry = changes.get((current["id"], old["id"]))
            if entry is None:
                assert new == old
            else:
                assert old == entry["predecessor"] and new == entry["replacement"]
                assert (new["id"], new["kind"], new["requirement"]) == (
                    old["id"],
                    old["kind"],
                    old["requirement"],
                )
                assert tuple(new["stdin"].split()) != tuple(old["stdin"].split())
                assert entry["derivation"]


@pytest.mark.integration
def test_replacement_oracles_and_regressions_match_five_native_references() -> None:
    import json
    from concurrent.futures import ThreadPoolExecutor

    from langbench.catalog.models import Variant
    from langbench.execution.grading import grade_cases
    from langbench.execution.sandbox import DockerSandbox

    catalog = Catalog(Path("catalogs/source-control-v1"))
    manifest = json.loads((catalog.root / "private-case-replacements.json").read_bytes())
    selected: dict[str, set[str]] = {}
    for entry in manifest["changes"]:
        selected.setdefault(entry["task"], set()).add(entry["case_id"])
    variants = tuple(
        variant
        for variant in catalog.variants()
        if variant.task in selected and variant.representation == "plain"
    )
    assert len(variants) == 50
    sandbox = DockerSandbox("langbench-runtime:java-v1")

    def validate(variant: Variant) -> str:
        cases = tuple(
            case for case in catalog.task(variant.task).cases if case.id in selected[variant.task]
        )
        reference = grade_cases(catalog, variant, catalog.reference(variant), sandbox, cases)
        assert reference.success, (variant.id, reference.model_dump())
        regressions = tuple(case for case in cases if case.kind == "regression")
        if regressions:
            starter = (catalog.directory(variant) / "starter" / variant.source).read_text()
            baseline = grade_cases(catalog, variant, starter, sandbox, regressions)
            assert baseline.success, (variant.id, baseline.model_dump())
        return variant.id

    with ThreadPoolExecutor(max_workers=5) as workers:
        verified = tuple(workers.map(validate, variants))
    assert len(set(verified)) == 50
