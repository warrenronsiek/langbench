# Reproduced exploratory white-paper tables

## Language comparisons (left minus right)

| Left / right | Pairs | Left / right correct | Difference (pp) | Pointwise family-bootstrap 95% interval (pp) | Family sign-flip p | Holm p (declared family) | Holm p (all 19) | Pair-independence McNemar p (sensitivity) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| python / javascript | 1200 | 454 / 449 | +0.42 | [-2.42, +3.25] | 0.818665 | 1 | 1 | 0.768786 |
| python / rust | 1200 | 454 / 404 | +4.17 | [+0.83, +7.50] | 0.0517578 | 0.310547 | 0.724609 | 0.000378905 |
| python / c | 1200 | 454 / 328 | +10.50 | [+6.83, +14.25] | 0.00158691 | 0.0142822 | 0.0285645 | 1.94354e-19 |
| python / java | 1200 | 454 / 404 | +4.17 | [+0.08, +8.58] | 0.102112 | 0.510559 | 1 | 0.000467085 |
| javascript / rust | 1200 | 449 / 404 | +3.75 | [+0.08, +7.67] | 0.106689 | 0.510559 | 1 | 0.0014739 |
| javascript / c | 1200 | 449 / 328 | +10.08 | [+6.00, +14.25] | 0.00125122 | 0.0125122 | 0.0237732 | 5.4074e-17 |
| javascript / java | 1200 | 449 / 404 | +3.75 | [-0.42, +8.50] | 0.170044 | 0.510559 | 1 | 0.00184056 |
| rust / c | 1200 | 404 / 328 | +6.33 | [+3.08, +10.42] | 0.00561523 | 0.0449219 | 0.0898438 | 5.8331e-08 |
| rust / java | 1200 | 404 / 404 | +0.00 | [-3.92, +4.17] | 1 | 1 | 1 | 1 |
| c / java | 1200 | 328 / 404 | -6.33 | [-9.17, -2.83] | 0.0112305 | 0.0786133 | 0.168457 | 2.46204e-08 |

## Secondary source and feedback comparisons

| Left / right | Pairs | Left / right correct | Difference (pp) | Pointwise family-bootstrap 95% interval (pp) | Family sign-flip p | Holm p (declared family) | Holm p (all 19) | Pair-independence McNemar p (sensitivity) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| plain / golfed | 1500 | 640 / 583 | +3.80 | [+1.93, +5.80] | 0.00390625 | 0.015625 | 0.0664062 | 0.0004091 |
| plain / no-implementation | 1500 | 640 / 545 | +6.33 | [+0.60, +11.80] | 0.0742188 | 0.222656 | 0.964844 | 1.38669e-07 |
| golfed / no-implementation | 1500 | 583 / 545 | +2.53 | [-2.07, +7.13] | 0.347656 | 0.694397 | 1 | 0.0408907 |
| checked / raw | 3000 | 1030 / 1009 | +0.70 | [-0.60, +1.97] | 0.347198 | 0.694397 | 1 | 0.31912 |

## Mandatory checking within language

| Left / right | Pairs | Left / right correct | Difference (pp) | Pointwise family-bootstrap 95% interval (pp) | Family sign-flip p | Holm p (declared family) | Holm p (all 19) | Pair-independence McNemar p (sensitivity) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| python: checked / raw | 600 | 229 / 225 | +0.67 | [-2.84, +4.33] | 0.797607 | 1 | 1 | 0.752033 |
| javascript: checked / raw | 600 | 228 / 221 | +1.17 | [-1.17, +3.83] | 0.513672 | 1 | 1 | 0.499897 |
| rust: checked / raw | 600 | 201 / 203 | -0.33 | [-2.67, +2.00] | 0.894531 | 1 | 1 | 0.908777 |
| c: checked / raw | 600 | 166 / 162 | +0.67 | [-2.50, +3.67] | 0.759766 | 1 | 1 | 0.746534 |
| java: checked / raw | 600 | 206 / 198 | +1.33 | [-1.67, +4.33] | 0.476562 | 1 | 1 | 0.409579 |
