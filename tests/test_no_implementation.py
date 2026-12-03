# @feature catalog
# @spec docs/features/catalog.md
"""Source controls keep public specifications and private expected behavior fixed."""

import ast
import json
from pathlib import Path
from shutil import copytree

import pytest

from langbench.catalog.models import Representation, Variant
from langbench.catalog.store import Catalog

ROOT = Path("catalogs/source-control-v1")


def test_no_implementation_representation_has_a_distinct_identity() -> None:
    value = json.loads(
        (ROOT / "business-vehicle-quotes/variants/java/plain/variant.json").read_bytes()
    )
    value["representation"] = "no-implementation"
    variant = Variant.model_validate(value)
    assert variant.condition == "no-implementation"
    assert variant.id == "business-vehicle-quotes/java/no-implementation"
    assert variant.legacy_naming is None
    assert Representation.NO_IMPLEMENTATION.value == "no-implementation"


def test_controls_preserve_all_nonimplementation_material(tmp_path: Path) -> None:
    from scripts.source_control_catalog import generate

    root = tmp_path / "catalog"
    copytree(ROOT, root)
    created = generate(root)
    assert len(created) == 100
    catalog = Catalog(root)
    assert len(catalog.variants()) == 300
    assert {v.condition for v in created} == {Representation.NO_IMPLEMENTATION}
    for variant in created:
        plain = catalog.variant(f"{variant.task}/{variant.language}/plain")
        origin = catalog.directory(plain)
        target = catalog.directory(variant)
        assert variant.build == plain.build and variant.run == plain.run
        assert (target / "reference" / variant.source).read_bytes() == (
            origin / "reference" / variant.source
        ).read_bytes()
        files = {
            p.relative_to(origin / "starter")
            for p in (origin / "starter").rglob("*")
            if p.is_file()
        }
        assert files == {
            p.relative_to(target / "starter")
            for p in (target / "starter").rglob("*")
            if p.is_file()
        }
        for name in files - {Path(variant.source)}:
            assert (origin / "starter" / name).read_bytes() == (
                target / "starter" / name
            ).read_bytes()
        source = (target / "starter" / variant.source).read_text()
        assert len(source) < 180
        if variant.language == "python":
            module = ast.parse(source)
            assert len(module.body) == 1 and isinstance(module.body[0], ast.FunctionDef)
            solve = module.body[0]
            assert solve.name == "solve" and len(solve.body) == 1
            assert isinstance(solve.body[0], ast.Return)
            assert isinstance(solve.body[0].value, ast.Constant)
        assert "calculate" not in source and "decode" not in source


def test_control_binding_rejects_added_public_scaffolding(tmp_path: Path) -> None:
    from scripts.source_control_catalog import check, generate

    root = tmp_path / "catalog"
    copytree(ROOT, root)
    generate(root)
    helper = root / "business-vehicle-quotes/variants/python/no-implementation/starter/helpers.py"
    helper.write_text("def calculate_quote(vehicle):\n    return 10\n")
    with pytest.raises(ValueError, match="Unexpected source-control file"):
        check(root)


@pytest.mark.integration
def test_minimal_text_and_numeric_entrypoints_build_and_run_in_every_language() -> None:
    import hashlib

    from langbench.execution.grading import grade
    from langbench.execution.sandbox import DockerSandbox
    from scripts.source_control_catalog import ControlValidation

    catalog = Catalog(ROOT)
    sandbox = DockerSandbox("langbench-runtime:java-v1", output_limit=8192)
    controls = [
        variant
        for variant in catalog.variants()
        if variant.representation == Representation.NO_IMPLEMENTATION
        and variant.task in {"business-vehicle-quotes", "cs-ledger"}
    ]
    assert len(controls) == 10
    for variant in controls:
        source = (catalog.directory(variant) / "starter" / variant.source).read_text()
        reference = catalog.reference(variant)
        result = ControlValidation(
            variant=variant.id,
            source_sha256=hashlib.sha256(source.encode()).hexdigest(),
            reference_sha256=hashlib.sha256(reference.encode()).hexdigest(),
            reference=grade(catalog, variant, reference, sandbox),
            placeholder=grade(catalog, variant, source, sandbox),
        )
        assert result.valid, result.model_dump()
