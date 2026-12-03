# @feature experiments
# @spec docs/features/experiments.md
from pathlib import Path


def test_matrix_cells_cover_every_variant_model_and_repetition() -> None:
    from langbench.catalog.store import Catalog
    from langbench.experiments.matrix import cells
    from langbench.experiments.plan import ExperimentConfig, freeze

    catalog = Catalog(Path("tasks"))
    config = ExperimentConfig.model_validate(
        {
            "name": "matrix-test",
            "repetitions": 3,
            "models": {
                "one": {"provider": "responses", "model": "test"},
                "two": {"provider": "responses", "model": "test-2"},
            },
        }
    )
    plan = freeze(config, catalog, "sha256:test")
    matrix = cells(plan, catalog)
    assert len(matrix) == len(catalog.variants()) * 2
    assert sum(cell.attempts for cell in matrix) == len(plan.attempts)
    assert all(cell.repetitions == (0, 1, 2) for cell in matrix)
    assert {cell.language for cell in matrix} == {"c", "rust", "python", "javascript"}
    assert all(cell.context == "complete-public-module" for cell in matrix)
    assert all(cell.feedback == "compile-and-execute" for cell in matrix)


def test_source_revision_matrix_declares_submission_and_public_feedback() -> None:
    from langbench.catalog.store import Catalog
    from langbench.experiments.matrix import cells
    from langbench.experiments.plan import ExperimentConfig, freeze

    catalog = Catalog(Path("tasks"))
    config = ExperimentConfig.model_validate(
        {
            "name": "source-matrix-test",
            "interaction": "source-revision",
            "models": {"one": {"provider": "responses", "model": "test"}},
            "variants": ["ledger/python/descriptive"],
            "repetitions": 1,
        }
    )
    cell = cells(freeze(config, catalog, "sha256:test"), catalog)[0]
    assert cell.interaction == "source-revision"
    assert cell.feedback == "compiler-and-public-examples"
