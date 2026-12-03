# Fixture development evidence

The initial legacy bytecode compiler/ordered backtracking VM was retained before
the extension. The evaluator oracle and five hand-computed interaction witnesses
were written first. Running `uv run python catalogs/depth-v4/author_regex.py --focused`
then failed in Docker with actual outputs `0, 0, 0, 0, 0`; the expected first four
were successful capture/backreference/lookahead matches. This was the intended
missing-feature failure, with normal compilation/process/output protocol.

After implementing the extension, the identical command passed all five witnesses.
The capture-history output was subsequently added, and the hand witnesses were
expanded to specify complete histories. This addition has regression and
differential evidence; a separate pre-implementation history-only red was not
retained. The generated legacy implementation remains available through
`native_program(False)` for inspection and every fixture verification.

Current narrow verification:

```
uv run python catalogs/depth-v4/author_regex.py --focused
uv run python catalogs/depth-v4/author_regex.py --check
uv run python catalogs/depth-v4/author_regex.py --verify
uv run python catalogs/depth-v4/author_regex.py --differential
```

These passed. `verification.json` records all eight native/naming variants, 1,120
hidden gold checks, 24 public checks, 320 retained-legacy regression checks,
identical baseline outputs, and seven normally executing faults killed by semantic
comparisons. `differential-verification.json` retains the exact 640 additional
random-AST inputs/answers and 2,560 native comparisons. These additional inputs
are fixture QA and are not primary evaluation attempts or holdout tasks.

All generated programs executed only in Docker. The immutable recursive AST
oracle and fixture authoring run on the host. No implementing model was called.

Peer review caught a capacity-proof error before freeze: the initial CAPTURE
work recurrence `Wa+2` did not account for multiple child successes. A retained
focused assertion uses three nested distinct captures over four ordered EMPTY
alternatives, with a nonempty full-match input. All four partial results fail,
closing twelve captures, while the original envelope reported ten. The focused
command failed on this exact undercount before changing the recurrence to
`Wa+2*Pa`, and passed after correction. The public envelope and proof now bound
total explored capture closes. The native matcher semantics are unchanged.
All 640 additional retained random-AST inputs satisfy the corrected envelope.
Direct successful three-group coverage was added before freeze, including group2;
the final 100 feature cases contain 72 positive matches and 28 negative results.
