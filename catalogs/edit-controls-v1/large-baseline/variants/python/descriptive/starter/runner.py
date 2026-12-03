import sys
from solution import solve, compile_program, run_ir, transport_control
for line in sys.stdin:
    mode, rest = line.strip().split(" ", 1)
    if mode == "9":
        print(transport_control(int(rest)))
    elif mode == "0":
        print(solve(rest))
    else:
        compiled = compile_program(rest)
        print(compiled if compiled == "UNSUPPORTED" else run_ir(compiled))
