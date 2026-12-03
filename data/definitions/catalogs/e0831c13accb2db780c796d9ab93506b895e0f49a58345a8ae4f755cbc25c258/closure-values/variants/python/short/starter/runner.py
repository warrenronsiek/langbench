import sys
from solution import solve, compile_program
from vm import run_ir
for line in sys.stdin:
    mode, rest = line.strip().split(" ", 1)
    if mode == "0":
        print(solve(rest))
    else:
        compiled = compile_program(rest)
        print(compiled if compiled == "UNSUPPORTED" else run_ir(compiled))
