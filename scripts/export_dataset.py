#!/usr/bin/env python3
# @feature history
# @spec docs/features/history.md
# @entrypoint main
"""Export portable measurement JSONL without publishing or running evaluations."""

import argparse
from pathlib import Path

from langbench.history.dataset import export_dataset, verify_dataset


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "source", type=Path, nargs="?", help="Results tree or one local run directory"
    )
    parser.add_argument("output", type=Path, nargs="?", help="Fresh measurement dataset directory")
    parser.add_argument(
        "--verify", type=Path, help="Verify a committed dataset without local run files"
    )
    args = parser.parse_args()
    if args.verify is not None:
        if args.source is not None or args.output is not None:
            parser.error("--verify takes a dataset path instead of source/output")
        manifest = verify_dataset(args.verify)
    else:
        if args.source is None or args.output is None:
            parser.error("export requires source and output")
        manifest = export_dataset(args.source, args.output)
    print(manifest.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
