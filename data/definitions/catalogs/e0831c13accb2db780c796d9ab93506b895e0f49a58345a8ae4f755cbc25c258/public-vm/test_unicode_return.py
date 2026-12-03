"""A malformed compiler string must be a typed VM rejection, not a process crash."""
import tempfile
from pathlib import Path
from langbench.execution.sandbox import DockerSandbox

sandbox = DockerSandbox("langbench-runtime:pilot")
with tempfile.TemporaryDirectory(prefix="langbench-vm-unicode-") as temporary:
    workspace = Path(temporary)
    (workspace / "vm.py").write_bytes((Path(__file__).resolve().parent / "python/vm.py").read_bytes())
    (workspace / "runner.py").write_text('from vm import run_ir\nprint(run_ir(chr(0xD800)))\n')
    observed = sandbox.run(workspace,"python3 runner.py",timeout=10)
assert observed.status == "exited" and observed.exit_code == 0, observed
assert observed.stdout == "IR_ERROR TOKEN\n", observed
print("malformed Unicode compiler return: PASS")
