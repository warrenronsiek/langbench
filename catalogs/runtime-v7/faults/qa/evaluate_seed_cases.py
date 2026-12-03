"""Docker-only held independent hand-seed agreement and complete IR expectations.

No candidate output is used to derive answers. Keep the original hand expectations
and any disagreement before a correction. This operation never calls a model.
"""
import argparse
import hashlib
import json
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

from langbench.execution.sandbox import DockerSandbox

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT.parents[1]
ORACLE = PROJECT / "catalogs/runtime-v6/control_oracle.py"
ORACLE_SHA = "bd80a86bcf74c93794aa8ea5907080b0469337b653a2a106348fc8b3cd1a8c0d"
IMAGE = "sha256:e9e1bf7231cb9a6d7f38b1b5b34841ab3affb05abfad1c262675ec02f533b754"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    if sha(ORACLE) != ORACLE_SHA:
        raise ValueError("Held independent oracle differs")
    original = json.loads(args.seeds.read_bytes())
    seeds = original["rows"]
    shutil.copyfile(args.seeds, args.output / "hand-seeds-before-evaluation.json")
    cases = []
    for seed in seeds:
        mode2 = seed["mode2_stdin"]
        if not mode2.startswith("2 "):
            raise ValueError("Hand seed mode2 framing differs")
        for mode in (2, 3):
            cases.append({"id": seed["task"] + "-" + seed["id"] + "-mode" + str(mode), "stdin": str(mode) + mode2[1:], "manual_expected_observable": seed["manual_expected"], "seed_id": seed["id"], "task": seed["task"], "role": seed["role"], "origin": "Independent held hand seed; complete IR from pinned independent declarative compiler oracle"})
    with TemporaryDirectory(prefix="langbench-v7-hand-oracle-") as temporary:
        workspace = Path(temporary)
        shutil.copyfile(ORACLE, workspace / "control_oracle.py")
        (workspace / "oracle_cli.py").write_text("import sys\nfrom control_oracle import oracle\nfor line in sys.stdin:\n    print(oracle(line.rstrip('\\n')))\n")
        execution = DockerSandbox(IMAGE, output_limit=1048576).run(workspace, "python3 oracle_cli.py", stdin="\n".join(c["stdin"] for c in cases) + "\n", timeout=30)
    lines = execution.stdout.splitlines()
    disagreements = []
    for index, case in enumerate(cases):
        observed = lines[index] if index < len(lines) else None
        case["stdout"] = observed
        observable = observed.split(" RUN ", 1)[1] if observed is not None and observed.startswith("IR ") and " RUN " in observed else observed
        if observable != case["manual_expected_observable"]:
            disagreements.append({"id": case["id"], "manual_expected": case["manual_expected_observable"], "oracle_observed": observable})
    evidence = {"image": IMAGE, "oracle_sha256": ORACLE_SHA, "hand_seed_path": str(args.seeds), "hand_seed_sha256": sha(args.seeds), "script_sha256": sha(Path(__file__)), "execution": execution.model_dump(mode="json"), "input_cases": len(cases), "observed_lines": len(lines), "hand_disagreements": disagreements, "cases": cases, "no_native_output_used_for_expectations": True}
    with (args.output / "evidence.json").open("x") as stream:
        stream.write(json.dumps(evidence, indent=2) + "\n")
    if execution.status != "exited" or execution.exit_code != 0 or len(lines) != len(cases) or disagreements:
        raise ValueError("Independent hand/oracle disagreement; preserve evidence and resolve explicitly before using expectations")
    with (args.output / "expected-cases.json").open("x") as stream:
        stream.write(json.dumps(cases, indent=2) + "\n")
    print(json.dumps({"cases": len(cases), "hand_disagreements": 0, "normal_oracle_exit": True, "expected_sha256": sha(args.output / "expected-cases.json")}))


if __name__ == "__main__":
    main()
