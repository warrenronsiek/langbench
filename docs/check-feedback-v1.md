# Compiler feedback and Java follow-up

The completed domain study found that C and Rust passed 155 of 960 attempts and
Python and JavaScript passed 182 of 960. Its language contrasts changed the
whole development environment. This follow-up measures the lift from checking
within a language and adds Java to the same task population.

| Arm | Languages | Editing tools | Completion feedback | Attempts |
| --- | --- | --- | --- | ---: |
| Historical checked | C, JavaScript, Python, Rust | Shell | Mandatory compile or syntax check | 1,920 retained |
| Legacy raw | C, JavaScript, Python, Rust | File operations | Model stops | 1,920 new |
| Java raw | Java | File operations | Model stops | 480 new |
| Java checked | Java | File operations | Mandatory `javac` check | 480 new |

Each language and feedback level crosses ten CS and ten business tasks, plain
and golfed source, four pinned OpenRouter models and three repetitions. The
logical matrix has 4,800 slots, including 2,880 new attempts. Historical results
retain their actual IDs across both source epochs, including the five restored
conversations. The earlier controls and interrupted pilot cohorts remain separate.

## What the model sees

All new arms use the same four native file tools to list public files, read a
file, replace the solution, or make an exact text edit. The tool handler can
acknowledge a write or return a file-operation error. It has no command runner.
The public contract, starter, runner and authored examples are available in
each arm. Hidden cases and reference solutions stay with the grader.

In a raw attempt, the model's completion message submits the current source.
Compilation and execution take place in the final Docker grader after editing
ends. In checked Java, that message requests a build of the exact current source
with the trusted runner. A failed build returns diagnostics and the model can
edit again within the same turn, token and time limits. The final grader is the
same in both Java arms and its case results stay outside the conversation.

Java's two arms share the workspace tool interface, runtime and timing budget.
Their contrast measures the mandatory compile and feedback policy. The historical
checked arms for the original four languages also let the model run its own
commands, so those contrasts combine tool access with the completion policy.
Compiler feedback can cover type errors, syntax errors and other build problems.

## Specimens and instruments

The original four-language raw arm uses `catalogs/domain-cross-v1` and its
original Docker image. Java uses the same 20 task contracts, input/output pairs
and regression/feature partition in `catalogs/domain-check-feedback-v1`. All
existing files in the frozen catalog are preserved byte for byte in that copy.
Java starters preserve the original starter behavior and Java references match
the frozen answers. The Java image adds OpenJDK 21.0.13 to the original image.
The original installed package versions were verified unchanged.
The new arms freeze exact image IDs, source and catalog hashes before dispatch.

DeepSeek V3-0324, Qwen3 14B, Qwen3 32B and Mistral Small 3.2 24B retain their
previous model IDs, routes, reasoning settings and until-success recovery policy.
Each attempt receives up to 12 accepted turns, 8,192 output tokens per request,
24,000 nominal reported tokens and 240 active seconds. Build and execution limits
remain those of the original study. The pooled collector uses up to eight workers
across the three arms, with the same shared per-route backoff and admission limits.
All arms share the original OpenRouter key baseline. The first controller
session uses the preregistered USD 10 usage guard. The operator approved a
USD 50 guard for the next clean controller session. The amendment preserves
the original baseline, the counter history, and each arm's frozen plan. The
counter measures key-wide usage, including activity outside this follow-up,
and provider reporting can lag in-flight charges.

The live controller keeps its session's limit until it closes. The
[staged amendment](../results/domain-check-feedback-v1/spend-amendment-001/amendment.json)
is used after a clean closure. A prior session with partial attempts requires
inspection before resuming. Run from the LangBench checkout with the usual
OpenRouter environment.

```sh
study=results/domain-check-feedback-v1
uv run --no-sync python -m scripts.feedback_run "$study/study.json" \
  --release "$study/preregistration-verification.json" --output "$study" \
  --existing resume --spend-amendment "$study/spend-amendment-001/amendment.json"
```

## Measurements

The primary measure is complete saved-source correctness per scheduled slot.
Report scheduled, recorded, graded and pending counts and normal completion
separately. Match each checked/raw contrast by task, model, language, representation
and repetition. Report the percentage-point lift, both-graded denominators and
the number of pairs that pass in only one arm. The Java contrast has a common
editing interface. Historical contrasts have different interfaces and source
epochs. Repetitions share task families, so these are descriptive effects for
the observed panel and specimens.

Record compiler checks, raw request usage and charges, retries, active time and
infrastructure wait. Raw arms must have an empty automatic-check history. A
failed provider exchange stays in the trace and recoverable retries keep the
conversation. Missing fees stay unavailable. Retained results are linked to
their original archive evidence and are never executed for this follow-up.
