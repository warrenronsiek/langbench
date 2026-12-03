# @feature catalog
# @spec docs/features/catalog.md
# @entrypoint Catalog
# @boundary JSON manifests and specimen source files are authored experimental data.
import json
from pathlib import Path
from shutil import copytree

from langbench.catalog.models import Task, Variant


class Catalog:
    def __init__(self, root: Path) -> None:
        self.root = root.resolve()
        self.tasks = tuple(
            Task.model_validate_json(path.read_text())
            for path in sorted(self.root.glob("*/task.json"))
        )
        self._variants = tuple(
            Variant.model_validate_json(path.read_text())
            for path in sorted(self.root.glob("*/variants/*/*/variant.json"))
        )
        if not self.tasks or not self._variants:
            raise ValueError(f"empty task catalog: {root}")
        if len({task.id for task in self.tasks}) != len(self.tasks):
            raise ValueError("duplicate task identifier")
        for task in self.tasks:
            if len({case.id for case in task.cases}) != len(task.cases):
                raise ValueError(f"duplicate case identifier: {task.id}")
            if len({case.id for case in task.examples}) != len(task.examples):
                raise ValueError(f"duplicate public example identifier: {task.id}")
        for variant in self._variants:
            self.task(variant.task)

    def variants(self) -> tuple[Variant, ...]:
        return self._variants

    def variant(self, identifier: str) -> Variant:
        for variant in self._variants:
            if variant.id == identifier:
                return variant
        raise ValueError(f"unknown variant: {identifier}")

    def task(self, identifier: str) -> Task:
        for task in self.tasks:
            if task.id == identifier:
                return task
        raise ValueError(f"unknown task: {identifier}")

    def directory(self, variant: Variant) -> Path:
        return self.root / variant.task / "variants" / variant.language / variant.condition

    def materialize(self, variant: Variant, destination: Path) -> None:
        """Expose only the public fixture; references and cases never cross this boundary."""
        copytree(self.directory(variant) / "starter", destination)
        (destination / "TASK.md").write_text(
            (self.root / variant.task / "contract.md").read_text()
            + f"\n\nEdit `{variant.source}`. Build: `{variant.build or '(none)'}`. "
            + f"Run: `{variant.run}`. The transport runner is fixed during grading.\n"
        )
        examples = self.task(variant.task).examples
        if examples:
            (destination / "public-tests.json").write_text(
                json.dumps([case.model_dump(mode="json") for case in examples], indent=2) + "\n"
            )

    def reference(self, variant: Variant) -> str:
        return (self.directory(variant) / "reference" / variant.source).read_text()
