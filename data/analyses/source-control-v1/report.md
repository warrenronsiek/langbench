# Source contribution and corrected CS evaluation

This study evaluates the code environment as the experimental condition. It asks whether existing plain or golfed source helps an implementing model when the public feature request, policy, fixed caller and examples remain available. Correctness requires all 65 evaluator cases. No LLM judge is used.

## Design and denominators

All 6000 scheduled attempts are recorded; 6000 are graded. The fresh CS population contains 4,500 attempts: ten tasks × five languages × three source conditions × five models × two feedback policies × three repetitions. Business contributes 1,500 fresh no-implementation attempts. These populations have different weights, so an overall success rate or an unadjusted source-arm average would not answer the source-contribution question.

The 21 CS inputs that duplicated public examples were replaced before freezing this study. Business cases, contracts, READMEs, callers and public examples are byte-equivalent to the historical catalogs. No-implementation starters retain only the required entry point and an empty or zero placeholder.

Raw editing exposes file operations only and withholds compiler and execution feedback. Checked completion requires a native syntax/compiler pass; a failed check may return build diagnostics within the original budget. Private behavioral grading occurs after editing. A passing build is not semantic correctness.

## Fresh results by model, domain and source

| model | domain | representation | feedback | Correct/scheduled | Graded | Ungraded | Normal completion |
| --- | --- | --- | --- | --- | --- | --- | --- |
| deepseek3 | business | no-implementation | checked | 2/150 | 150 | 0 | 149 |
| deepseek3 | business | no-implementation | raw | 0/150 | 150 | 0 | 150 |
| deepseek3 | cs | golfed | checked | 105/150 | 150 | 0 | 149 |
| deepseek3 | cs | golfed | raw | 99/150 | 150 | 0 | 150 |
| deepseek3 | cs | no-implementation | checked | 72/150 | 150 | 0 | 149 |
| deepseek3 | cs | no-implementation | raw | 75/150 | 150 | 0 | 150 |
| deepseek3 | cs | plain | checked | 116/150 | 150 | 0 | 150 |
| deepseek3 | cs | plain | raw | 108/150 | 150 | 0 | 150 |
| haiku55 | business | no-implementation | checked | 130/150 | 150 | 0 | 147 |
| haiku55 | business | no-implementation | raw | 129/150 | 150 | 0 | 147 |
| haiku55 | cs | golfed | checked | 143/150 | 150 | 0 | 150 |
| haiku55 | cs | golfed | raw | 144/150 | 150 | 0 | 149 |
| haiku55 | cs | no-implementation | checked | 146/150 | 150 | 0 | 147 |
| haiku55 | cs | no-implementation | raw | 146/150 | 150 | 0 | 148 |
| haiku55 | cs | plain | checked | 142/150 | 150 | 0 | 150 |
| haiku55 | cs | plain | raw | 148/150 | 150 | 0 | 150 |
| mistral24 | business | no-implementation | checked | 1/150 | 150 | 0 | 141 |
| mistral24 | business | no-implementation | raw | 1/150 | 150 | 0 | 150 |
| mistral24 | cs | golfed | checked | 31/150 | 150 | 0 | 140 |
| mistral24 | cs | golfed | raw | 27/150 | 150 | 0 | 150 |
| mistral24 | cs | no-implementation | checked | 31/150 | 150 | 0 | 139 |
| mistral24 | cs | no-implementation | raw | 29/150 | 150 | 0 | 149 |
| mistral24 | cs | plain | checked | 38/150 | 150 | 0 | 128 |
| mistral24 | cs | plain | raw | 39/150 | 150 | 0 | 146 |
| qwen14 | business | no-implementation | checked | 0/150 | 150 | 0 | 149 |
| qwen14 | business | no-implementation | raw | 0/150 | 150 | 0 | 149 |
| qwen14 | cs | golfed | checked | 0/150 | 150 | 0 | 139 |
| qwen14 | cs | golfed | raw | 0/150 | 150 | 0 | 148 |
| qwen14 | cs | no-implementation | checked | 1/150 | 150 | 0 | 149 |
| qwen14 | cs | no-implementation | raw | 0/150 | 150 | 0 | 150 |
| qwen14 | cs | plain | checked | 0/150 | 150 | 0 | 140 |
| qwen14 | cs | plain | raw | 0/150 | 150 | 0 | 143 |
| qwen32 | business | no-implementation | checked | 3/150 | 150 | 0 | 146 |
| qwen32 | business | no-implementation | raw | 5/150 | 150 | 0 | 149 |
| qwen32 | cs | golfed | checked | 20/150 | 150 | 0 | 116 |
| qwen32 | cs | golfed | raw | 14/150 | 150 | 0 | 144 |
| qwen32 | cs | no-implementation | checked | 19/150 | 150 | 0 | 142 |
| qwen32 | cs | no-implementation | raw | 26/150 | 150 | 0 | 149 |
| qwen32 | cs | plain | checked | 30/150 | 150 | 0 | 136 |
| qwen32 | cs | plain | raw | 19/150 | 150 | 0 | 140 |

## Fresh results by language

| domain | language | representation | feedback | Correct/scheduled | Graded | Ungraded | Normal completion |
| --- | --- | --- | --- | --- | --- | --- | --- |
| business | c | no-implementation | checked | 27/150 | 150 | 0 | 145 |
| business | c | no-implementation | raw | 26/150 | 150 | 0 | 150 |
| business | java | no-implementation | checked | 27/150 | 150 | 0 | 147 |
| business | java | no-implementation | raw | 25/150 | 150 | 0 | 150 |
| business | javascript | no-implementation | checked | 27/150 | 150 | 0 | 149 |
| business | javascript | no-implementation | raw | 31/150 | 150 | 0 | 147 |
| business | python | no-implementation | checked | 29/150 | 150 | 0 | 146 |
| business | python | no-implementation | raw | 26/150 | 150 | 0 | 148 |
| business | rust | no-implementation | checked | 26/150 | 150 | 0 | 145 |
| business | rust | no-implementation | raw | 27/150 | 150 | 0 | 150 |
| cs | c | golfed | checked | 45/150 | 150 | 0 | 136 |
| cs | c | golfed | raw | 47/150 | 150 | 0 | 146 |
| cs | c | no-implementation | checked | 38/150 | 150 | 0 | 144 |
| cs | c | no-implementation | raw | 37/150 | 150 | 0 | 149 |
| cs | c | plain | checked | 56/150 | 150 | 0 | 136 |
| cs | c | plain | raw | 52/150 | 150 | 0 | 147 |
| cs | java | golfed | checked | 62/150 | 150 | 0 | 144 |
| cs | java | golfed | raw | 55/150 | 150 | 0 | 150 |
| cs | java | no-implementation | checked | 56/150 | 150 | 0 | 145 |
| cs | java | no-implementation | raw | 56/150 | 150 | 0 | 148 |
| cs | java | plain | checked | 61/150 | 150 | 0 | 143 |
| cs | java | plain | raw | 62/150 | 150 | 0 | 147 |
| cs | javascript | golfed | checked | 69/150 | 150 | 0 | 144 |
| cs | javascript | golfed | raw | 63/150 | 150 | 0 | 148 |
| cs | javascript | no-implementation | checked | 61/150 | 150 | 0 | 149 |
| cs | javascript | no-implementation | raw | 66/150 | 150 | 0 | 149 |
| cs | javascript | plain | checked | 71/150 | 150 | 0 | 138 |
| cs | javascript | plain | raw | 61/150 | 150 | 0 | 144 |
| cs | python | golfed | checked | 62/150 | 150 | 0 | 139 |
| cs | python | golfed | raw | 58/150 | 150 | 0 | 149 |
| cs | python | no-implementation | checked | 66/150 | 150 | 0 | 147 |
| cs | python | no-implementation | raw | 68/150 | 150 | 0 | 150 |
| cs | python | plain | checked | 72/150 | 150 | 0 | 149 |
| cs | python | plain | raw | 73/150 | 150 | 0 | 149 |
| cs | rust | golfed | checked | 61/150 | 150 | 0 | 131 |
| cs | rust | golfed | raw | 61/150 | 150 | 0 | 148 |
| cs | rust | no-implementation | checked | 48/150 | 150 | 0 | 141 |
| cs | rust | no-implementation | raw | 49/150 | 150 | 0 | 150 |
| cs | rust | plain | checked | 66/150 | 150 | 0 | 138 |
| cs | rust | plain | raw | 66/150 | 150 | 0 | 142 |

Counts retain scheduled denominators and every ungraded observation. Normal completion reports the harness status separately from semantic correctness.

## Primary matched comparisons

Source comparisons below use only the fresh CS population. Feedback comparisons pair identical model, task, language, source and repetition coordinates. The left-only/right-only counts use pairs with both grades available.

| Domain | Axis | Left | Right | Scheduled pairs | Both graded | Unavailable | Left only correct | Right only correct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cs | source | plain | no-implementation | 1500 | 1500 | 0 | 209 | 114 |
| cs | source | golfed | no-implementation | 1500 | 1500 | 0 | 183 | 145 |
| cs | feedback | raw | checked | 2250 | 2250 | 0 | 174 | 194 |
| business | feedback | raw | checked | 750 | 750 | 0 | 17 | 18 |

## Secondary historical business comparisons

Each historical plain/golfed business attempt is joined to the fresh no-implementation attempt with the same model, task, language, feedback and repetition. The same new control appears once against each old source condition; these are two comparisons, not twice as many independent new observations. All 3,000 historical pairs remain present, including unavailable grades.

File-interface-matched rows cover all raw arms, checked Java OpenRouter and both Haiku arms. These are descriptive comparisons across separate execution epochs, not randomized causal estimates. The old checked non-Java OpenRouter attempts had shell access; those rows are shell-confounded and excluded from any clean source-effect interpretation.

| Model | Feedback | Old source | Comparability | Pairs | Both graded | Unavailable | Old correct | Noimpl correct | Old only correct | Noimpl only correct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| deepseek3 | checked | golfed | file-interface-matched-historical | 30 | 30 | 0 | 1 | 1 | 1 | 1 |
| deepseek3 | checked | golfed | legacy-shell-confounded | 120 | 120 | 0 | 10 | 1 | 10 | 1 |
| deepseek3 | checked | plain | file-interface-matched-historical | 30 | 30 | 0 | 9 | 1 | 9 | 1 |
| deepseek3 | checked | plain | legacy-shell-confounded | 120 | 120 | 0 | 49 | 1 | 48 | 0 |
| deepseek3 | raw | golfed | file-interface-matched-historical | 150 | 150 | 0 | 8 | 0 | 8 | 0 |
| deepseek3 | raw | plain | file-interface-matched-historical | 150 | 150 | 0 | 75 | 0 | 75 | 0 |
| haiku55 | checked | golfed | file-interface-matched-historical | 150 | 150 | 0 | 145 | 130 | 20 | 5 |
| haiku55 | checked | plain | file-interface-matched-historical | 150 | 150 | 0 | 145 | 130 | 20 | 5 |
| haiku55 | raw | golfed | file-interface-matched-historical | 150 | 150 | 0 | 144 | 129 | 20 | 5 |
| haiku55 | raw | plain | file-interface-matched-historical | 150 | 150 | 0 | 145 | 129 | 20 | 4 |
| mistral24 | checked | golfed | file-interface-matched-historical | 30 | 30 | 0 | 1 | 0 | 1 | 0 |
| mistral24 | checked | golfed | legacy-shell-confounded | 120 | 120 | 0 | 0 | 1 | 0 | 1 |
| mistral24 | checked | plain | file-interface-matched-historical | 30 | 30 | 0 | 10 | 0 | 10 | 0 |
| mistral24 | checked | plain | legacy-shell-confounded | 120 | 120 | 0 | 16 | 1 | 15 | 0 |
| mistral24 | raw | golfed | file-interface-matched-historical | 150 | 150 | 0 | 2 | 1 | 2 | 1 |
| mistral24 | raw | plain | file-interface-matched-historical | 150 | 150 | 0 | 60 | 1 | 60 | 1 |
| qwen14 | checked | golfed | file-interface-matched-historical | 30 | 30 | 0 | 0 | 0 | 0 | 0 |
| qwen14 | checked | golfed | legacy-shell-confounded | 120 | 120 | 0 | 0 | 0 | 0 | 0 |
| qwen14 | checked | plain | file-interface-matched-historical | 30 | 30 | 0 | 0 | 0 | 0 | 0 |
| qwen14 | checked | plain | legacy-shell-confounded | 120 | 120 | 0 | 2 | 0 | 2 | 0 |
| qwen14 | raw | golfed | file-interface-matched-historical | 150 | 150 | 0 | 0 | 0 | 0 | 0 |
| qwen14 | raw | plain | file-interface-matched-historical | 150 | 150 | 0 | 9 | 0 | 9 | 0 |
| qwen32 | checked | golfed | file-interface-matched-historical | 30 | 30 | 0 | 0 | 0 | 0 | 0 |
| qwen32 | checked | golfed | legacy-shell-confounded | 120 | 120 | 0 | 1 | 3 | 1 | 3 |
| qwen32 | checked | plain | file-interface-matched-historical | 30 | 30 | 0 | 0 | 0 | 0 | 0 |
| qwen32 | checked | plain | legacy-shell-confounded | 120 | 120 | 0 | 3 | 3 | 3 | 3 |
| qwen32 | raw | golfed | file-interface-matched-historical | 150 | 150 | 0 | 2 | 5 | 2 | 5 |
| qwen32 | raw | plain | file-interface-matched-historical | 150 | 150 | 0 | 31 | 5 | 31 | 5 |

## Resources for the new study only

API USD is the provider-reported subtotal over captured requests. Missing charges and token usage remain explicit; a subtotal is not a complete charge total when any component is unavailable. Historical baseline spend is not added again.

| Model | Scheduled | API requests | Known tokens ≥ | Reported USD subtotal | Missing charges | Missing token requests | Missing traces |
| --- | --- | --- | --- | --- | --- | --- | --- |
| deepseek3 | 1200 | 6161 | 6795521 | 2.40339050 | 87 | 87 | 0 |
| mistral24 | 1200 | 6328 | 7767829 | 0.77946422500 | 65 | 65 | 0 |
| qwen14 | 1200 | 6319 | 5489054 | 0.70193016 | 101 | 101 | 0 |
| qwen32 | 1200 | 9829 | 9621987 | 0.92072456 | 2105 | 2105 | 0 |

Subscription CLI token counts and estimate subtotals have their own table. They do not establish subscription billed USD and are not added to API charges.

| Model | Scheduled | CLI requests | Known tokens | CLI USD estimate subtotal | Missing usage | Missing estimates | Missing traces | Billed USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| haiku55 | 1200 | 5377 | 22181468 | 4.273100620000000012726 | 0 | 0 | 0 | Unavailable |

## Interpretation and reproducibility

These are twenty authored task families crossed with models and environments, not 6,000 independent problems. High no-implementation success would show that the current detailed documentation can suffice without existing source; it would not show that readability is unimportant in broader maintenance work. Language differences include compiler, syntax, ecosystem and representation effects. Mandatory checking does not isolate type-system strength, and compiler diagnostics can help only when they reach another editing request.

The machine-readable primary report and observation table retain outcomes, statuses, accounting and fresh pair IDs. `business-secondary.json` retains every historical matched ID and its comparability classification. `narrative-inputs.json` binds all source and table inputs and every narrative output. Rendering makes no model, program, grading or Nexus calls.

