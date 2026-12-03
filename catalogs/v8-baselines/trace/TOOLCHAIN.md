# Toolchain and fixed caller

Python 3.13 standard library: `python3 runner.py`.
JavaScript Node 20 standard library: `node runner.mjs`.
Rust 1.85 standard library: build `rustc --edition=2021 -O runner.rs -o program`,
then run `./program`.
C11 GCC14 standard library: build `gcc -std=c11 -O2 runner.c -o program`, then run
`./program`.

Only the designated solution module is replaceable; runner files are fixed.
The program receives one valid numeric packet per input line and must emit exactly
one result line per packet. No runtime installation is available or necessary.
