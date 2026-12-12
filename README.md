# Binisaya-Calibrated Similarity

**A Cebuano-Parameterized Editex and Syllable-Stress Pipeline for Confusable Drug Name Detection**

[Explore Likoliko](https://likoliko-v3.vercel.app/) · [Preview the review portal](https://confusable-drugs.vercel.app/demo.html) · [Read the evaluation](docs/evaluation.md) · [Run the evaluator](#run-the-evaluator)

If pharmacists have time to inspect only 100 medicine-name pairs, which 100 should they see first? This University of San Carlos research project investigates whether modeling how Cebuano speakers may pronounce medicine names helps prioritize **look-alike and sound-alike (LASA)** pairs.

This is the main research repository. It explains the study, reports preliminary findings and provides code for comparing rankings. The applications live in separate repositories.

## Project directory

| Project | What you can do | Website | Source |
| --- | --- | --- | --- |
| **Binisaya-Calibrated Similarity** | Study the method and compare two rankings on the same pairs | [Evaluation notes](docs/evaluation.md) | [Python evaluator](evaluate_rankings.py) |
| **Confusable Drugs** | Explore the blinded review workflow and see how the study tracks progress | [Public preview](https://confusable-drugs.vercel.app/demo.html) | [Team repository](https://github.com/frenzteriod-hub/confusable-drugs) |
| **Likoliko v3** | Generate Cebuano pronunciation candidates or compare two written names | [Current demo](https://likoliko-v3.vercel.app/) | [Source · private](https://github.com/frenxpog1/likoliko-v3) |
| **LITOK v2** | Explore the earlier prototype with multiple pronunciation profiles | [Original demo](https://litok-v2.vercel.app/) | Historical source recorded as `frenzteriod-hub/litok-v2` at `f973fe6`. Current access is unverified. |

**Study participants** can use [reviewer sign-in](https://confusable-drugs.vercel.app/login.html). The [admin dashboard](https://confusable-drugs.vercel.app/admin-dashboard.html) belongs to the same portal and requires administrator access. Visitors can use the public preview without an account.

## How the study works

1. **Build the name index.** The Philippine FDA registry snapshot contained 31,208 product records. The team derived an index of 25,167 names. Multiple product records can share a name.
2. **Find candidate pairs.** The pipeline screens names for potential resemblance, retains a 30,000-pair shortlist and selects a shared workload of 20,000 pairs for expert review.
3. **Score spelling and pronunciation separately.** Written similarity captures names that look alike. English pronunciation provides a comparison point. The Cebuano model generates plausible readings and compares them across four components.
4. **Collect independent judgments.** Three reviewers classify each pair as LASA, Not LASA or Needs discussion. The review interface hides model scores and ranks.
5. **Compare rankings.** Each method ranks the same eligible pairs. Average precision summarizes the ranking, while precision at a fixed review budget measures what reviewers find near the top.

### What goes into the Cebuano score?

| Component | What it compares |
| --- | --- |
| Adjusted ALINE | Phonetic alignment after accounting for pronunciation-path costs |
| Cebuano Editex | Spelling edits with reduced costs for grouped letters such as **f/p** and **v/b** |
| Syllable shape | Similarity between the structures of corresponding syllables |
| Stress | Agreement in estimated stress position, using a penultimate-stress assumption |

The thesis assigns equal weight to each available component. When stress is undefined, each remaining component receives one third of the weight. The generated pronunciations are hypotheses that still require speaker validation.

**Why the demo score differs.** LITOK v2 evolved into Likoliko v3, which defaults to Cebuano in both workflows. Try *Bioflu* in **Adapt a word** to see multiple possible readings. **Compare two names** combines an ALINE-style score with BI-SIM and normalized edit similarity. Use that display to explore pronunciation and spelling. Use the thesis scoring specification for the four-component research comparison.

## Preliminary findings

The historical poster snapshot contained **27,860 individual judgments**. Only **696 pairs** had responses from all three reviewers. On those pairs, the corrected Cebuano composite placed 95 majority-positive pairs in the first 100. A Kondrak–Dorr-style comparator placed 97.

Only 74 of the 696 pairs received unanimous ratings. The study has yet to establish whether Cebuano adaptation improves ranking quality. These scores prioritize candidates for research review and cannot determine whether a medicine is safe to prescribe or dispense.

[See the comparison table, agreement analysis and limitations →](docs/evaluation.md)

## Run the evaluator

From the repository root, use Python 3 with the standard library.

```bash
python3 evaluate_rankings.py examples/rankings.csv --k 2 4
python3 -m unittest discover -s tests
```

The [four synthetic pairs](examples/rankings.csv) illustrate how rank order changes the result. At a budget of two, the baseline finds one positive pair and the corrected ranking finds both. At a budget of four, each finds the same two positives.

For your own evaluation, provide a CSV with the header `pair_id,label,baseline,corrected`. Use one unique ID per pair, a binary reference label (1 for LASA, 0 otherwise) and two numeric scores where higher means more similar. Resolve or exclude ambiguous labels under a documented policy first. The evaluator consumes existing scores. It does not generate pronunciations or retrieve reviewer records.

## Research priorities

The AIRLiC 2027 revision focuses on aligning the batch scorer with the documented formula, improving reviewer agreement, measuring each component’s contribution and testing generalization on independent pairs. See the [evaluation checklist](docs/evaluation.md#what-would-make-the-comparison-reproducible) for the proposed checks.
