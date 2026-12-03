"""Full300-case fixture validation through the actual fixed-runner Docker grader."""

import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from langbench.catalog.store import Catalog
from langbench.execution.grading import grade
from langbench.execution.sandbox import DockerSandbox
from langbench.execution.submission import public_feedback, source_edits_packet


ROOT = Path(__file__).resolve().parents[1]
IMAGE = "sha256:e9e1bf7231cb9a6d7f38b1b5b34841ab3affb05abfad1c262675ec02f533b754"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with args.output.open("x") as reserved:
        reserved.write('{"status":"reserved","meaning":"fixture execution started; no model calls"}\n')
    catalog = Catalog(ROOT)
    sandbox = DockerSandbox(IMAGE, output_limit=1048576)
    task = catalog.task("reentrant-control")
    assert len(task.cases) == 300 and len(task.examples) == 8
    packets = ROOT / "qa/public-packets"
    packets.mkdir(exist_ok=True)
    rows = []
    for variant in catalog.variants():
        source_path = catalog.directory(variant) / "starter" / variant.source
        starter = source_path.read_bytes().decode("utf-8")
        reference = catalog.reference(variant)
        gold = grade(catalog, variant, reference, sandbox, execution_seconds=30)
        baseline = grade(catalog, variant, starter, sandbox, execution_seconds=30)
        public_gold = public_feedback(catalog, variant, reference, sandbox, execution_seconds=30)
        public_starter = public_feedback(catalog, variant, starter, sandbox, execution_seconds=30)
        with TemporaryDirectory(prefix="langbench-control-packet-") as temporary:
            workspace = Path(temporary) / "work"
            catalog.materialize(variant, workspace)
            packet = source_edits_packet(catalog, variant, workspace).encode("utf-8")
            public_paths = sorted(str(path.relative_to(workspace)) for path in workspace.rglob("*") if path.is_file())
        (packets / (variant.language + ".json")).write_bytes(packet)
        expected_bytes = sum(len(case.stdout.encode()) + 1 for case in task.cases)
        observed_bytes = None if gold.execution is None else len(gold.execution.stdout.encode()) + len(gold.execution.stderr.encode())
        valid = (gold.success and public_gold.success and not baseline.success
                 and baseline.build.exit_code == 0 and baseline.execution is not None
                 and baseline.execution.status == "exited" and baseline.execution.exit_code == 0
                 and baseline.protocol_error is None
                 and all(case.passed for case in baseline.cases if case.kind == "regression")
                 and all(case.actual == "UNSUPPORTED" and not case.passed for case in baseline.cases if case.kind == "feature")
                 and len([case for case in baseline.cases if case.kind == "regression"]) == 64
                 and len([case for case in baseline.cases if case.kind == "feature"]) == 236
                 and all(case.passed for case in public_starter.cases if case.kind == "regression")
                 and all(case.actual == "UNSUPPORTED" for case in public_starter.cases if case.kind == "feature"))
        row = dict(variant=variant.id, valid=valid,
                   source_sha256=hashlib.sha256(starter.encode()).hexdigest(),
                   reference_sha256=hashlib.sha256(reference.encode()).hexdigest(),
                   packet=dict(bytes=len(packet), sha256=hashlib.sha256(packet).hexdigest(), public_files=public_paths),
                   whole_stream=dict(cases=300, expected_stdout_bytes=expected_bytes,
                       observed_combined_bytes=observed_bytes, capture_limit_bytes=1048576,
                       expected_capture_headroom_bytes=1048576-expected_bytes,
                       program_seconds=30, no_batching=True,
                       observed_execution_seconds=None if gold.execution is None else gold.execution.seconds),
                   gold=gold.model_dump(mode="json"), starter=baseline.model_dump(mode="json"),
                   public_gold=public_gold.model_dump(mode="json"), public_starter=public_starter.model_dump(mode="json"))
        rows.append(row)
        args.output.write_text(json.dumps(dict(status="running", image=sandbox.image, rows=rows), indent=2) + "\n")
        print(variant.id, "PASS" if valid else "FAIL", "whole300 +8public; starter64legacy/236unsupported", flush=True)
    report = dict(status="passed" if all(row["valid"] for row in rows) else "failed",
                  image=sandbox.image, runtime_output_bytes=1048576, program_seconds=30,
                  family_count=1, variants=4, hidden_cases=300, public_examples=8, rows=rows)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    assert report["status"] == "passed", "Full fixture mismatch retained; do not repair or rescore silently"


if __name__ == "__main__":
    main()
