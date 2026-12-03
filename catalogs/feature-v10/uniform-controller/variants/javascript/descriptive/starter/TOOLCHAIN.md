# Fixed tools and execution environment

The editable solution is one UTF-8 module. The runner is fixed during grading.
Use only the standard library. The solution must not access files, invoke other
programs, access the network or install dependencies. Each input line produces
one complete output line. The task and public examples are TASK.md and
public-tests.json. Hidden checks are unavailable.

Build: `node --check solution.mjs && node --check runner.mjs`. Run: `node runner.mjs`.
The image provides Python3.13.5, Node20.19.2, Rust1.85.1 and GCC14.2.0.
Available text tools include grep, sed and python3; rg is not installed.

Builds and programs run in networkless Docker with one CPU,768MiB and immutable
image sha256:e9e1bf7231cb9a6d7f38b1b5b34841ab3affb05abfad1c262675ec02f533b754.
The public workspace is writable through the supplied shell. Only the designated
solution is collected; grading reconstructs the pristine runner. Do not rely on
edits to runners or extra files. Grading permits40seconds for build,30seconds for
the entire stream,1,048,576 combined captured bytes and262,144 source bytes.

Each conversation allows60turns,1200seconds,720000reported tokens and
provider-default response output. Each shell command has at most90seconds within
remaining attempt time. A provider turn has the remaining attempt time. Tool
errors can be inspected and corrected inside the original budget. Save and check
the intended module before finishing; its final source receives one hidden grade.
