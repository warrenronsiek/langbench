# Increment one integer

The supplied module already implements the legacy interpreter, compiler and IR
VM. Preserve all behavior in modes0 and1. Implement the small `transport_control`
operation used by the fixed runner for mode9: input `9 x`, with decimal integer
-1000000 <= x <=1000000, must print decimal `x + 1`. Each input line is independent.
There is no new language, compiler or VM behavior to implement in this task.

Only the designated solution module is editable. The fixed runner, public API
documents and toolchain are visible and remain fixed during grading. The complete
module is supplied; the exact ordered edit response is described by the transport
instructions. After public examples pass, empty edits are valid in later rounds.
Do not assume public success ends the conversation: all three rounds are retained.
