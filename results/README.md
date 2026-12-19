# Whose concerns appear on the list?

[Research overview](../README.md) · [Aggregate CSV](december-2026.csv) · [Evaluation rules](../docs/evaluation.md) · [October snapshot](../docs/october-snapshot.md)

## December 19, 2026

Three pharmacists in Central Visayas had entered 34,133 judgments on a list of 20,000 pairs. They reviewed written drug names with the model scores hidden. A flag could reflect a concern about appearance, sound or both. Each reviewer’s decision counts in their own comparison even when neither colleague flagged the pair.

**Matched sample.** Of 2,190 pairs with three responses, 2,189 had a yes or no decision from everyone. One other pair had two flags and a request for discussion. It contributes to the complete majority comparison only. The following rows use the 2,189 matched pairs throughout.

| Flags counted | All available in matched list | KD-style at 100 | Composite at 100 | KD-style at 500 | Composite at 500 |
| --- | ---: | ---: | ---: | ---: | ---: |
| R1 | 2,111 | 92 | 87 | 464 | 466 |
| R2 | 1,944 | 89 | 87 | 456 | 459 |
| R3 | 302 | 54 | 56 | 139 | 176 |
| At least two pharmacists | 1,939 | 93 | 88 | 461 | 467 |
| All three pharmacists | 240 | 42 | 42 | 98 | 134 |

### Why a majority count can hide a change

In the first 500 pairs, the composite included 36 more pairs with three flags and 30 fewer with exactly two. That gives six additional majority flags. The gain in unanimous flags appeared at 500 checks. At 100, the methods each retrieved 42.

R3 alone flagged 19 pairs. The composite placed eight in the first 100 and KD-style placed four there. At 500 those counts were 14 and 13. These 19 cases would be missed if every comparison used the majority as the target.

### How the full ranking differs

On the 2,190 complete cases, KD-style achieved 0.9222 average precision against majority flags. The composite reached 0.9133. For R3 on the matched set, the composite reached 0.4213 versus 0.3046 for KD-style. Removing the bonus for shared initial letters from KD-style raised R3 average precision to 0.4237. Substituting the first Litok pronunciation while keeping the bonus gave 0.3054. These comparisons help separate the effect of pronunciation from the effect of rewarding shared initials.

**How much time does the reviewer have?** Removing the bonus also changed which list led at different cutoffs. Among the first 100 pairs, the English variant without the bonus included 66 of R3’s flags and the composite included 56. At 500, the same variant included 166 and the composite included 176. These exploratory comparisons show why the number of pairs a pharmacist can review matters.

### What can be reproduced?

The scores reorder the historical list. A later candidate rebuild shared 11,214 of the 20,000 pairs when matching exact names and their brand or generic types in either order. A different candidate list needs its own evaluation.

The CSV contains aggregate results for the two original ranking methods. It omits individual decisions, pair identifiers and pronunciation profiles. The examples reproduce the calculation on synthetic data. Recomputing the study counts requires the authorized inputs. The panel judged possible confusion in written pairs. Individual decisions do not reveal which language or cue motivated a flag.

Run `python3 tools/plot_results.py` from the project root to regenerate the chart from the aggregate CSV. Each row compares two methods on the same set of decisions. The study did not train on a designated split or reserve an independent test set.
