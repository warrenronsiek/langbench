import re
import sys
from solution import solve, compile_program, run_ir, solve_control, compile_control, run_control_ir, transport_probe

def present(ir, packets):
    if ir == "UNSUPPORTED":
        return ir
    outputs = [run_control_ir(ir, packet) for packet in packets]
    for output in outputs:
        if output == "UNSUPPORTED" or output.startswith("IR_ERROR "):
            return output
    normalized = " ".join(str(int(part)) for part in ir.split())
    if len(outputs) == 1:
        return "IR " + normalized + " RUN " + outputs[0]
    return "IR " + normalized + " RUN1 " + outputs[0] + " RUN2 " + outputs[1]

for line in sys.stdin:
    mode, rest = line.strip().split(" ", 1)
    if mode == "6":
        print(transport_probe(int(rest)))
    elif mode == "0":
        print(solve(rest))
    elif mode == "1":
        compiled = compile_program(rest)
        print(compiled if compiled == "UNSUPPORTED" else run_ir(compiled))
    elif mode == "2":
        print(solve_control(rest))
    else:
        spans = list(re.finditer(r"[^ \t\r\n]+", rest))
        parts = [span.group(0) for span in spans]
        if mode == "4":
            count = int(parts[0])
            ir = "" if count == 0 else rest[spans[1].start():spans[count].end()]
            packets = [" ".join(parts[1 + count:])]
        else:
            end = 2 + 5 * int(parts[0])
            program = " ".join(parts[:end])
            ir = compile_control(program)
            count = int(parts[end])
            packets = [" ".join(parts[end:end + 1 + count])]
            if mode == "5":
                packets.append(" ".join(parts[end + 1 + count:]))
        print(present(ir, packets))
