# Fixed runtime

Image: `sha256:e9e1bf7231cb9a6d7f38b1b5b34841ab3affb05abfad1c262675ec02f533b754`.
Python3.13.5; Node20.19.2; Rust1.85.1; GCC14.2.0.
The C build uses `gcc -std=c11 -O0 runner.c -o program`; Rust uses
`rustc --edition=2021 runner.rs -o program`. Python and JavaScript use the fixed
runner with `python3 runner.py` and `node runner.mjs`, respectively. No dependencies
may be installed. The process has no network or host tools. The per-process
combined stdout/stderr capture limit is1,048,576 bytes; this does not change the
legacy language or VM limits documented in the other public files.
