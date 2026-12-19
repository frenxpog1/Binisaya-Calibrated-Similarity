# October 2026 · Historical poster results

[Research overview](../README.md) · [Ranking evaluator](../evaluate_rankings.py) · [Worked test](../tests/test_worked_example.py)

The [December analysis](../results/README.md) extends this snapshot and evaluates each reviewer separately. This page retains the earlier numbers for comparison.

## What counted as a reviewed pair?

Three reviewers independently assessed the same queue. They could choose **LASA**, **Not LASA** or **Needs discussion**. The portal hid algorithm scores and ranks. A pair counted as complete once all three reviewers submitted a judgment, even if their answers differed.

The historical poster snapshot answers two different questions.

| Question | Calculation | Coverage |
| --- | --- | ---: |
| How many individual judgments had been saved? | 27,860 / (20,000 × 3) | 46.43% |
| How many pairs had all three judgments? | 696 / 20,000 | 3.48% |

A reviewer can label thousands of pairs before the other reviewers reach those same pairs. This explains why judgment coverage can be much higher than complete-pair coverage. The live dashboard changes as work continues. The following analysis uses the frozen 696 pairs.

## How did the responses overlap?

For the exploratory comparison, a pair needed two votes for LASA or two votes for Not LASA. A pair without either majority would remain unresolved. Of the 696 complete pairs, 642 had a LASA majority and 54 had a Not LASA majority.

Only **74 pairs** had unanimous ratings. Across the three response categories, observed pairwise agreement was 40.42% and expected agreement from the category frequencies was 55.91%. Fleiss’ κ was **−0.3514**. This means agreement fell below the level expected under that chance model.

A majority is useful for an initial ranking comparison, but an independent adjudication could change these labels. Future rounds should record visual similarity and spoken similarity separately and use a shared decision rule.

## How did the rankings compare?

Each method ranked the same 696 pairs. **Average precision (AP)** summarizes how early majority-positive pairs appear across the ranking. **Precision at 100** asks how many of the first 100 pairs received a positive majority.

| Ranking method | AP | Positive pairs in the top 100 |
| --- | ---: | ---: |
| Spelling similarity | 0.9424 | 95 |
| English ALINE | 0.9411 | 96 |
| Kondrak–Dorr-style comparator | 0.9533 | 97 |
| Stored Cebuano composite | 0.9423 | 95 |
| Corrected Cebuano composite | 0.9422 | 95 |

The corrected composite trailed the Kondrak–Dorr-style comparator by 0.0111 AP. The paired 95% bootstrap interval for that difference was −0.0228 to +0.0010. It includes zero, so this comparison does not establish which method performs better.

The positive share was already 92.24%. With the evaluator’s grouped thresholds, assigning every pair the same score would give AP of 0.9224. **An AP of 0.9422 does not mean 94.22% clinical accuracy.** These results apply to an incomplete, preselected review set.

## What would make the comparison reproducible?

1. Freeze the queue and record its identifier, export date, scoring revision and configuration hash. A rebuilt queue can have the same size and different pairs.
2. Preserve all three original ratings. Report missing, unresolved and adjudicated cases separately.
3. Compare every method on identical pair IDs. Document pronunciation paths, component weights, missing stress and tie handling.
4. Remove one component at a time and recompute the best path for each pair. Keep a separate evaluation set for testing any weights learned from labels.
5. Report prevalence, AP, precision at fixed budgets and uncertainty together. Check name overlap between development and evaluation sets.

## Evidence and access

The workflow follows thesis draft 0.9, sections 5.3–5.4 and Appendix B. The counts come from the historical poster snapshot. The ranking and agreement estimates come from the preliminary conference analysis of that cohort. The public example uses synthetic scores. Reproducing the historical table requires the authorized paired score and judgment export.
