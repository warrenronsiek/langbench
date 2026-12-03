"""Bind the precall valid-CR regression to the independent trusted Docker oracle."""

import hashlib
import json
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

from langbench.execution.sandbox import DockerSandbox


ROOT = Path(__file__).resolve().parent
IMAGE = "sha256:e9e1bf7231cb9a6d7f38b1b5b34841ab3affb05abfad1c262675ec02f533b754"
PROGRAM = '''import json
from control_oracle import oracle
case=json.load(open("counterexample.json"))
stdin=case["stdin"].removesuffix("\\n")
expected=case["expected"].removesuffix("\\n")
actual=oracle(stdin)
assert actual==expected,(actual,expected)
json.dump({"id":"internal-CR-mode4","stdin":stdin,"stdout":actual,
 "origin":"Independent pre-call fixed-runner audit; hand expected before native red, then trusted oracle agreement",
 "original_native_C_outcome":"exit139 caused by fixed-runner truncation at internal CR; repaired before implementing-model attempts",
 "oracle_expected_equals_hand_expected":True},open("raw-cr-expected.json","w"),indent=2)
print("PASS valid internal ASCII CR oracle")
'''


def main():
    out = ROOT / "raw-cr-oracle"
    out.mkdir(exist_ok=False)
    sandbox = DockerSandbox(IMAGE, output_limit=1048576)
    with TemporaryDirectory(prefix="langbench-raw-cr-oracle-") as temporary:
        workspace = Path(temporary)
        shutil.copyfile(ROOT / "inputs/oracle/control_oracle.py", workspace / "control_oracle.py")
        shutil.copyfile(ROOT / "inputs/raw-cr-counterexample-red.json", workspace / "counterexample.json")
        (workspace / "check.py").write_text(PROGRAM)
        result = sandbox.run(workspace, "python3 check.py", timeout=30)
        if (workspace / "raw-cr-expected.json").exists():
            shutil.copyfile(workspace / "raw-cr-expected.json", out / "raw-cr-expected.json")
    (out / "execution.json").write_text(result.model_dump_json(indent=2) + "\n")
    manifest = dict(image=sandbox.image, oracle_sha256=hashlib.sha256((ROOT / "inputs/oracle/control_oracle.py").read_bytes()).hexdigest(),
                    counterexample_sha256=hashlib.sha256((ROOT / "inputs/raw-cr-counterexample-red.json").read_bytes()).hexdigest())
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    assert result.status == "exited" and result.exit_code == 0
    print(result.model_dump_json())


if __name__ == "__main__":
    main()
