#!/usr/bin/env python3
# @feature architecture-tooling
# @spec docs/features/architecture-tooling.md
# @entrypoint inspect_repository
# @boundary This scanner recognizes dynamic type names as source text, not domain values.
"""Explore harness ownership; benchmark specimens are deliberately outside this scanner."""

import argparse
import ast
import re
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Entry:
    path: Path
    features: tuple[str, ...]
    specs: tuple[str, ...]
    entrypoints: tuple[str, ...]
    symbols: tuple[str, ...]


def inspect_repository(root: Path) -> tuple[tuple[Entry, ...], tuple[str, ...]]:
    entries = []
    errors = []
    files = sorted(
        path
        for folder in ("src", "tests", "scripts", ".githooks", "containers")
        for path in (root / folder).rglob("*")
        if path.is_file()
        and (
            path.suffix in (".py", ".sh")
            or path.name in ("Dockerfile", "pre-commit")
            or path.name.startswith("Dockerfile.")
        )
    )
    for path in files:
        relative = path.relative_to(root)
        text = path.read_text()
        header = "\n".join(text.splitlines()[:12])
        features = tuple(re.findall(r"^# @feature (\S+)", header, re.MULTILINE))
        specs = tuple(re.findall(r"^# @spec (\S+)", header, re.MULTILINE))
        entrypoints = tuple(re.findall(r"^# @entrypoint (\S+)", header, re.MULTILINE))
        if not features:
            errors.append(f"{relative}: missing @feature")
        if not specs:
            errors.append(f"{relative}: missing @spec")
        matched_features: set[str] = set()
        for spec in specs:
            target = root / spec
            if not target.is_file():
                errors.append(f"{relative}: missing spec {spec}")
                continue
            match = re.search(r"\A---\nfeature: (\S+)\n---", target.read_text())
            if match is None or match[1] not in features:
                errors.append(f"{relative}: spec feature does not match {spec}")
            else:
                matched_features.add(match[1])
        if set(features) != matched_features:
            errors.append(f"{relative}: each feature needs its matching spec")
        if re.search(r"\b(Any|JsonValue)\b", text) and "@boundary" not in header:
            errors.append(f"{relative}: dynamic data requires an explanatory @boundary")
        symbols = []
        if path.suffix == ".py":
            tree = ast.parse(text, filename=str(path))
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    symbols.append(f"{node.name}:{node.lineno}")
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    arguments = [*node.args.posonlyargs, *node.args.args, *node.args.kwonlyargs]
                    arguments += [value for value in (node.args.vararg, node.args.kwarg) if value]
                    for argument in arguments:
                        if argument.arg not in ("self", "cls") and argument.annotation is None:
                            errors.append(
                                f"{relative}:{node.lineno}: untyped parameter {argument.arg}"
                            )
                    if node.returns is None:
                        errors.append(f"{relative}:{node.lineno}: untyped return {node.name}")
        entries.append(Entry(relative, features, specs, entrypoints, tuple(symbols)))
    declared = {feature for entry in entries for feature in entry.features}
    for feature in sorted(declared):
        if not any(feature in entry.features and entry.entrypoints for entry in entries):
            errors.append(f"{feature}: no declared entrypoint")
    return tuple(entries), tuple(errors)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--list", action="store_true")
    mode.add_argument("--lint", action="store_true")
    mode.add_argument("--feature")
    args = parser.parse_args()
    entries, errors = inspect_repository(args.root)
    if args.lint:
        for error in errors:
            print(error)
        if not errors:
            print(f"Feature graph valid: {len(entries)} harness code files; specimens excluded.")
        return int(bool(errors))
    selected = tuple(
        entry for entry in entries if not args.feature or args.feature in entry.features
    )
    if not selected:
        parser.error(f"unknown feature: {args.feature}")
    specs = {spec for entry in selected for spec in entry.specs}
    if args.feature:
        for spec in sorted(specs):
            print(f"\n{spec}\n{(args.root / spec).read_text()}")
        for entry in selected:
            print(
                f"{entry.path}: entrypoints={', '.join(entry.entrypoints)}; "
                f"symbols={', '.join(entry.symbols)}"
            )
    else:
        for feature in sorted({feature for entry in entries for feature in entry.features}):
            print(f"{feature}: {sum(feature in entry.features for entry in entries)} files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
