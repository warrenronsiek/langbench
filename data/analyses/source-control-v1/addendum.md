# Supplemental source and compiler exposure analysis

All denominators are scheduled attempts or matched pairs; source correctness uses the existing private grades. No model calls, program execution, or regrading occur.

## Direct fresh CS plain versus golfed

| Scope | Pairs | Both graded | Unavailable | Plain correct | Golfed correct | Plain only | Golfed only |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| all fresh CS | 1500 | 1500 | 0 | 640 | 583 | 155 | 98 |
| deepseek3 | 300 | 300 | 0 | 224 | 204 | 60 | 40 |
| haiku55 | 300 | 300 | 0 | 290 | 287 | 13 | 10 |
| mistral24 | 300 | 300 | 0 | 77 | 58 | 47 | 28 |
| qwen14 | 300 | 300 | 0 | 0 | 0 | 0 | 0 |
| qwen32 | 300 | 300 | 0 | 49 | 34 | 35 | 20 |
| c | 300 | 300 | 0 | 108 | 92 | 36 | 20 |
| java | 300 | 300 | 0 | 123 | 117 | 29 | 23 |
| javascript | 300 | 300 | 0 | 132 | 132 | 24 | 24 |
| python | 300 | 300 | 0 | 145 | 120 | 34 | 9 |
| rust | 300 | 300 | 0 | 132 | 122 | 32 | 22 |
| checked | 750 | 750 | 0 | 326 | 299 | 75 | 48 |
| raw | 750 | 750 | 0 | 314 | 284 | 80 | 50 |

## Checked-arm compiler exposure

A harness failure is counted separately from its exact diagnostic appearing as a user message in a later captured request. Successful model response linkage is a further, separate measure. Repeated history counts once per failed check; assistant text and file-tool output do not count.

| Scope | Scheduled checked | Attempts checked | Pass / fail checks | Failures in later request | With model response | No later request | Final-source passing attempts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| all checked | 3000 | 2953 | 2856 / 389 | 356 | 356 | 33 | 2856 |
| deepseek3 | 600 | 600 | 597 / 39 | 39 | 39 | 0 | 597 |
| haiku55 | 600 | 594 | 594 / 0 | 0 | 0 | 0 | 594 |
| mistral24 | 600 | 589 | 548 / 166 | 149 | 149 | 17 | 548 |
| qwen14 | 600 | 590 | 577 / 32 | 31 | 31 | 1 | 577 |
| qwen32 | 600 | 580 | 540 / 152 | 137 | 137 | 15 | 540 |
| c | 600 | 593 | 561 / 119 | 111 | 111 | 8 | 561 |
| java | 600 | 590 | 579 / 57 | 51 | 51 | 6 | 579 |
| javascript | 600 | 590 | 580 / 34 | 31 | 31 | 3 | 580 |
| python | 600 | 590 | 581 / 41 | 39 | 39 | 2 | 581 |
| rust | 600 | 590 | 555 / 138 | 124 | 124 | 14 | 555 |

The JSON retains each check's after-turn index, source and feedback hashes, zero-based first matching request and model-response indices, exact pair IDs, and groups by model/language/domain/source. Request capture does not by itself prove provider processing; the response-linked column is stricter. Passing Python/JavaScript syntax checks do not establish type-system benefit. A passing compiler check establishes buildability, and diagnostic exposure alone does not establish a benefit or actual repair.

The primary report retains normal-completion-plus-correctness outcomes, unavailable accounting and all status denominators. Historical business controls are secondary in the main narrative. This addendum's source contrast uses fresh CS only; twenty shared synthetic families and repeated translations are not thousands of independent problems.
