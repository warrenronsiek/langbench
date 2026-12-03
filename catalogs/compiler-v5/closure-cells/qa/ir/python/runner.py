import sys
from solution import compile_program
for line in sys.stdin: print(compile_program(line.strip()))
