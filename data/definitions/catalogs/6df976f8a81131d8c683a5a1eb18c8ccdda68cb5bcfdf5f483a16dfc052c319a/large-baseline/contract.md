# Increment one integer in the supplied module

The supplied module is a working interpreter, compiler and virtual machine.
Implement `transport_probe(value)` so it returns the integer `value + 1`.
The fixed runner calls this operation for input `6 value`; it prints that integer
as one decimal output line. Inputs satisfy -1000000 <= value <= 1000000.
Preserve all existing behavior in modes0 through5. Input lines remain independent.
No other language, compiler, VM or control-state behavior needs to change.

Use the supplied `langbench_shell` tool to read the source, edit the designated
solution file, build or syntax-check it, and execute the fixed runner on public
inputs. The source begins as a correct working module plus the small identity
implementation of this operation. Read `TOOLCHAIN.md` for filenames and commands.
Only the designated solution module is editable; the runner and documents remain
fixed during grading. Keep standard-library dependencies and the documented APIs.
The final solution must preserve the working module and implement the increment.
