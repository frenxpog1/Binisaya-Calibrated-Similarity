# Binisaya-Calibrated Similarity

**Which potentially confusing drug names should a pharmacist review first?**

A University of San Carlos research project on Cebuano-informed screening of look-alike and sound-alike (LASA) drug names. This repository scores pairs with supplied pronunciations and measures which concerns appear early in a ranked list.

[Score a pair](docs/SCORING.md) · [Evaluate a ranking](docs/evaluation.md) · [Read the findings](results/README.md) · [Explore the review portal](https://confusable-drugs.vercel.app/demo.html) · [Try Likoliko](https://likoliko-v3.vercel.app/)

## What changed in the first 500 pairs?

Three pharmacists gave definite decisions on the same **2,189 pairs**. We counted each pharmacist’s concerns separately, including pairs flagged by only one person. The Cebuano-informed composite placed **176 of R3’s 302 flags** in the first 500. The KD-style English baseline placed **139** there.

![Change in flags compared with the English baseline. At 100 checks, the composite had two more R3 flags and the same 42 unanimous flags. At 500 it had 37 more R3 flags and 36 more unanimous flags.](results/review-limits.svg)

At 500 checks, the gain of 37 for R3 includes a net gain of 36 pairs flagged by all three pharmacists. The rows overlap. Across the full list, the English baseline had higher average precision for majority flags. [See the counts, definitions and limits](results/README.md).

## Try it locally

Use Python 3.10 or newer. These examples run on invented inputs. No account, API key or database is needed. With [uv](https://docs.astral.sh/uv/), run these commands from the repository root.

```sh
uv sync --locked
uv run --frozen binisaya-score examples/pair.json
uv run --frozen binisaya-evaluate examples/toy_rankings.csv --budgets 3 5
uv run --frozen python -m unittest discover -s tests
```

<details>
<summary>Use Python and pip instead</summary>

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
binisaya-score examples/pair.json
binisaya-evaluate examples/toy_rankings.csv --budgets 3 5
python -m unittest discover -s tests
```

For Windows, see the [scorer setup](docs/SCORING.md). The [multi-reviewer evaluator](docs/evaluation.md) can also run without installing the scoring dependency.

</details>

| Task | Input | What to look for |
| --- | --- | --- |
| Score two names | [Pair with alternative readings](examples/pair.json) | The second reading of *Foluvem* best matches *Polubem*. The composite is 0.956786. |
| Compare two lists | [Scores with three sets of votes](examples/toy_rankings.csv) | Among the first three pairs, R3 has 3 flags with the composite and 1.5 expected flags with KD-style because of a tie. |
| Evaluate one binary reference | [Original four-row example](examples/rankings.csv) | Run `python3 evaluate_rankings.py examples/rankings.csv --k 2 4`. The original command still works. |

## How the score works

The scorer compares combinations of supplied readings. It averages sound alignment, Editex spelling similarity, syllable similarity and a stress proxy derived from syllable counts. If either name has one syllable, the other three features share the weight. The output includes the selected readings, component scores and English and spelling baselines.

The [scoring guide](docs/SCORING.md) walks through one pair. The [evaluation guide](docs/evaluation.md) explains missing votes, discussion responses, average precision and ties. The package starts with supplied readings. The example does not require the private pronunciation engine.

## Related projects

| Project | Role |
| --- | --- |
| **Binisaya-Calibrated Similarity** | Research score, ranking evaluation, tests and [aggregate results](results/december-2026.csv) |
| [Confusable Drugs](https://github.com/frenxpog1/confusable-drugs) | Candidate generation and a [score-blind review preview](https://confusable-drugs.vercel.app/demo.html) with fictional pairs |
| [Likoliko v3](https://likoliko-v3.vercel.app/) | Interactive Cebuano readings and a separate three-feature comparison demo. Its source repository is private. |
| [LITOK v2](https://litok-v2.vercel.app/) | Earlier pronunciation prototype |

## Research background

Our Cebuano study at the University of San Carlos builds on [PoC-PhOCA](https://github.com/Mango-Cats/PoC-PhOCA/tree/63ce072a32d2a45a5395a2aea0c60efb6aeea205), developed by Ganituen and colleagues at De La Salle University. Their work on adapting spellings before comparing pronunciation informed the design of this study. We also ran their published implementation as a separate comparison.

Our contribution here is a way to score multiple possible readings and measure which concerns reach a pharmacist within a fixed number of reviews. We compare that ranking with a baseline adapted from [Kondrak and Dorr](https://doi.org/10.1016/j.artmed.2005.07.005).

## Research use and citation

The released examples contain no individual study votes. The [October snapshot](docs/october-snapshot.md) documents an earlier stage of review. A ranking indicates which pairs to examine. The study did not measure medication errors or test listeners with recorded speech.

For the software citation, use [CITATION.cff](CITATION.cff) and identify the exact commit. To report an issue, use an invented example and omit private study files.
