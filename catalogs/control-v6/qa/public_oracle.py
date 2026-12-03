"""Run trusted public expectation oracles only in the frozen Docker runtime."""

import argparse
import hashlib
import json
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

from langbench.execution.sandbox import DockerSandbox


ROOT = Path(__file__).resolve().parent
IMAGE = "sha256:e9e1bf7231cb9a6d7f38b1b5b34841ab3affb05abfad1c262675ec02f533b754"
PROGRAM = '''import json
from compiler_author import compile_oracle, LEGACY
from control_oracle import oracle, compile_control, solve_control, run_control_ir
rows=[]
for case in json.load(open("public-inputs.json")):
    line=case["stdin"]
    mode,rest=line.split(" ",1)
    if mode=="0": answer=LEGACY["oracle"](rest)
    elif mode=="1": answer="IR "+compile_oracle(rest)+" RUN "+LEGACY["oracle"](rest)
    else: answer=oracle(line)
    if mode=="5":
        _,first=answer.split(" RUN1 ",1); first,second=first.split(" RUN2 ",1)
        runs=[first,second]
    elif mode in ("1","3","4"): runs=[answer.split(" RUN ",1)[1]]
    else: runs=[answer]
    assert runs==case["manual_runs"],(case["id"],runs,case["manual_runs"])
    if mode in ("2","3","5"):
        words=rest.split(); end=2+5*int(words[0]); program=" ".join(words[:end])
        packets=words[end:]; first=int(packets[0])+1
        packet_list=[packets[:first]]
        if mode=="5":packet_list.append(packets[first:])
        ir=compile_control(program)
        for packet,expected in zip(packet_list,runs):
            packet=" ".join(packet)
            assert solve_control(program+" "+packet)==run_control_ir(ir,packet)==expected,case["id"]
    rows.append({**case,"stdout":answer})
json.dump(rows,open("public-expected.json","w"),indent=2)
print(json.dumps({"status":"passed","public_cases":len(rows),"manual_observables_agree":True}))
'''


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=False)
    sandbox = DockerSandbox(IMAGE, output_limit=1048576)
    with TemporaryDirectory(prefix="langbench-control-public-oracle-") as temporary:
        workspace = Path(temporary)
        for path in (ROOT / "inputs/oracle").glob("*.py"):
            shutil.copyfile(path, workspace / path.name)
        shutil.copyfile(ROOT / "public-inputs-before-oracle.json", workspace / "public-inputs.json")
        (workspace / "oracle_cli.py").write_text(PROGRAM)
        result = sandbox.run(workspace, "python3 oracle_cli.py", timeout=30)
        generated = workspace / "public-expected.json"
        if generated.exists():
            shutil.copyfile(generated, args.output_dir / generated.name)
    (args.output_dir / "execution.json").write_text(result.model_dump_json(indent=2) + "\n")
    inputs = [ROOT / "public-inputs-before-oracle.json", *(ROOT / "inputs/oracle").glob("*.py")]
    manifest = {
        "image": sandbox.image,
        "input_sha256": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest() for path in inputs},
        "meaning": "Hand observable checks plus evaluator oracle; AST and IR share the high-level semantic kernel and are not independent executions.",
    }
    (args.output_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(result.model_dump_json(indent=2))
    assert result.status == "exited" and result.exit_code == 0


if __name__ == "__main__":
    main()
