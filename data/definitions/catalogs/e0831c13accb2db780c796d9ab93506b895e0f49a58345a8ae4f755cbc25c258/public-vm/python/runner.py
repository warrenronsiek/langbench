import sys
from vm import run_ir
for line in sys.stdin:
    print(run_ir(line.rstrip("\n")))
