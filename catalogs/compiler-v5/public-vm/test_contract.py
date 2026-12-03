"""Fixed VM behavioral boundary; all generated execution occurs in DockerSandbox."""
import importlib.util
from pathlib import Path

specification = importlib.util.spec_from_file_location("vm_author",Path(__file__).resolve().parents[1] / "vm_author.py")
author = importlib.util.module_from_spec(specification)
specification.loader.exec_module(author)
constant_ir = "1 1 5 0 1 -1 -1 0 0 3 0 0 1 7 30 0"
cases = [
    {"id":"integer-with-original-fuel", "input":constant_ir,
     "expected":"IR " + constant_ir + " RUN OK I 7 F 4 T 0 H 0"},
    {"id":"noninteger-ir", "input":"not-an-integer", "expected":"IR_ERROR TOKEN"},
    {"id":"wrong-version", "input":"2 1 5 0 1 -1 -1 0 0 3 0 0 1 7 30 0", "expected":"IR_ERROR HEADER"},
    {"id":"short-instruction", "input":"1 1 5 0 1 -1 -1 0 0 3 0 0 1 7 30", "expected":"IR_ERROR LENGTH"},
]
author.verify_cases(cases)
print("fixed VM handwritten valid/invalid IR: PASS")
