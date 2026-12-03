# @feature catalog
# @spec docs/features/catalog.md
# @entrypoint generate
# @entrypoint verify
# @boundary Private authoring and native validation JSON remain outside solver workspaces.
"""Build minimal-entrypoint controls while retaining public context and private oracles."""

import argparse
import hashlib
import json
import re
from pathlib import Path

from langbench.catalog.models import Language, Record, Representation, SpecimenLanguage, Variant
from langbench.catalog.store import Catalog
from langbench.execution.grading import Grade, grade
from langbench.execution.sandbox import DockerSandbox

LANGUAGES: tuple[SpecimenLanguage, ...] = (*Language, "java")
STUBS: dict[tuple[SpecimenLanguage, str], str] = {
    (Language.PYTHON, "String"): 'def solve(line: str) -> str:\n    return ""\n',
    (Language.PYTHON, "i64"): "def solve(line: str) -> int:\n    return 0\n",
    (Language.JAVASCRIPT, "String"): 'export function solve(line) {\n    return "";\n}\n',
    (Language.JAVASCRIPT, "i64"): "export function solve(line) {\n    return 0;\n}\n",
    (Language.RUST, "String"): "pub fn solve(_line: &str) -> String {\n    String::new()\n}\n",
    (Language.RUST, "i64"): "pub fn solve(_line: &str) -> i64 {\n    0\n}\n",
    (Language.C, "String"): (
        "#include <stdlib.h>\n#include <string.h>\n\nchar *solve(char *line) {\n"
        '    (void)line;\n    return "";\n}\n'
    ),
    (Language.C, "i64"): (
        "#include <stdlib.h>\n#include <string.h>\n\nlong long solve(char *line) {\n"
        "    (void)line;\n    return 0;\n}\n"
    ),
    (
        "java",
        "String",
    ): 'class Solution {\n    static String solve(String line) {\n        return "";\n    }\n}\n',
    (
        "java",
        "i64",
    ): 'class Solution {\n    static String solve(String line) {\n        return "";\n    }\n}\n',
}


class ControlValidation(Record):
    variant: str
    source_sha256: str
    reference_sha256: str
    reference: Grade
    placeholder: Grade

    @property
    def valid(self) -> bool:
        return (
            self.reference.success
            and self.placeholder.build.exit_code == 0
            and self.placeholder.execution is not None
            and self.placeholder.execution.exit_code == 0
            and self.placeholder.protocol_error is None
            and not self.placeholder.success
            and any(not case.passed for case in self.placeholder.cases if case.kind == "feature")
        )


def generated_files(root: Path) -> dict[Path, bytes]:
    catalog = Catalog(root)
    if len(catalog.tasks) != 20:
        raise ValueError("The source control requires the twenty held task families")
    files: dict[Path, bytes] = {}
    origins = []
    for task in catalog.tasks:
        rust = catalog.variant(f"{task.id}/rust/plain")
        rust_source = (catalog.directory(rust) / "starter" / rust.source).read_text()
        signatures = re.findall(
            r"pub\s+fn\s+solve\s*\([^)]*\)\s*->\s*(String|i64)\s*\{", rust_source
        )
        if len(signatures) != 1:
            raise ValueError("Expected one supported public solve result type: " + task.id)
        for language in LANGUAGES:
            plain = catalog.variant(f"{task.id}/{language}/plain")
            golfed = catalog.variant(f"{task.id}/{language}/golfed")
            old, terse = catalog.directory(plain), catalog.directory(golfed)
            public = {
                p.relative_to(old / "starter"): p.read_bytes()
                for p in (old / "starter").rglob("*")
                if p.is_file()
            }
            other = {
                p.relative_to(terse / "starter"): p.read_bytes()
                for p in (terse / "starter").rglob("*")
                if p.is_file()
            }
            if public.keys() != other.keys() or any(
                public[name] != other[name] for name in public if str(name) != plain.source
            ):
                raise ValueError("Existing nonimplementation public materials differ: " + plain.id)
            variant = plain.model_copy(
                update={
                    "representation": Representation.NO_IMPLEMENTATION,
                    "structure": "minimal-entrypoint",
                }
            )
            target = catalog.root / task.id / "variants" / language / variant.condition
            source = STUBS[language, signatures[0]].encode()
            public[Path(variant.source)] = source
            files.update({target / "starter" / name: raw for name, raw in public.items()})
            reference = (old / "reference" / plain.source).read_bytes()
            files[target / "reference" / variant.source] = reference
            files[target / "variant.json"] = (
                variant.model_dump_json(indent=2, exclude_none=True) + "\n"
            ).encode()
            origins.append(
                {
                    "variant": variant.id,
                    "source_sha256": hashlib.sha256(source).hexdigest(),
                    "private_reference_sha256": hashlib.sha256(reference).hexdigest(),
                    "public_files": {
                        str(name): hashlib.sha256(raw).hexdigest()
                        for name, raw in public.items()
                        if str(name) != variant.source
                    },
                }
            )
    files[catalog.root / "no-implementation-provenance.json"] = (
        json.dumps(
            {
                "schema_version": 1,
                "origin": "Deterministic minimal public entrypoints; constant placeholder outputs",
                "generator": "scripts/source_control_catalog.py",
                "private_reference_origin": "Byte-identical to the corresponding plain reference",
                "public_material_origin": (
                    "Byte-identical to plain and golfed apart from the solution file"
                ),
                "variants": origins,
            },
            indent=2,
        )
        + "\n"
    ).encode()
    return files


def generate(root: Path) -> tuple[Variant, ...]:
    for path, contents in generated_files(root).items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(contents)
    return tuple(
        v for v in Catalog(root).variants() if v.representation == Representation.NO_IMPLEMENTATION
    )


def check(root: Path) -> None:
    expected_files = generated_files(root)
    catalog = Catalog(root)
    for variant in catalog.variants():
        if variant.representation != Representation.NO_IMPLEMENTATION:
            continue
        for path in catalog.directory(variant).rglob("*"):
            if path.is_symlink() or path.is_file() and path not in expected_files:
                raise ValueError("Unexpected source-control file: " + str(path))
    for path, expected in expected_files.items():
        if path.is_symlink() or not path.is_file() or path.read_bytes() != expected:
            raise ValueError("Generated source-control evidence differs: " + str(path))


def verify(root: Path, image: str, output: Path) -> tuple[ControlValidation, ...]:
    check(root)
    catalog = Catalog(root)
    variants = [
        v for v in catalog.variants() if v.representation == Representation.NO_IMPLEMENTATION
    ]
    if len(variants) != 100:
        raise ValueError("Expected all one hundred minimal-entrypoint variants")
    sandbox = DockerSandbox(image, output_limit=8192)
    checks = []
    output.parent.mkdir(parents=True, exist_ok=True)
    for variant in variants:
        source = (catalog.directory(variant) / "starter" / variant.source).read_text()
        reference = catalog.reference(variant)
        item = ControlValidation(
            variant=variant.id,
            source_sha256=hashlib.sha256(source.encode()).hexdigest(),
            reference_sha256=hashlib.sha256(reference.encode()).hexdigest(),
            reference=grade(catalog, variant, reference, sandbox),
            placeholder=grade(catalog, variant, source, sandbox),
        )
        checks.append(item)
        output.write_text(
            json.dumps(
                {
                    "image": sandbox.image,
                    "scheduled": 100,
                    "verified": len(checks),
                    "passed": len(checks) == 100 and all(c.valid for c in checks),
                    "checks": [c.model_dump(mode="json") for c in checks],
                },
                indent=2,
            )
            + "\n"
        )
        if not item.valid:
            raise ValueError("Invalid no-implementation fixture: " + variant.id)
    return tuple(checks)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("generate", "check", "verify"))
    parser.add_argument("--catalog", type=Path, default=Path("catalogs/source-control-v1"))
    parser.add_argument("--image", default="langbench-runtime:java-v1")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.action == "generate":
        print(f"Generated {len(generate(args.catalog))} minimal-entrypoint variants")
    elif args.action == "check":
        check(args.catalog)
        print("All minimal-entrypoint specimens and bindings match")
    else:
        if args.output is None:
            parser.error("Native verification requires --output")
        print(f"Verified {len(verify(args.catalog, args.image, args.output))} native controls")


if __name__ == "__main__":
    main()
