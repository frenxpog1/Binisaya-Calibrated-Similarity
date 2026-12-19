# Evaluating a review list

A pair can matter to one pharmacist even when two colleagues leave it unflagged. The evaluator counts each pharmacist’s flags separately. Two additional measures describe how much the pharmacists’ concerns overlap.

## Run the example

From the repository root, use Python 3.10 or later. This command uses only the standard library.

```sh
PYTHONPATH=src python3 -m binisaya_similarity.metrics examples/toy_rankings.csv --budgets 3 5
```

The [example](../examples/toy_rankings.csv) contains ten invented records. The votes and scores illustrate the calculation. They do not come from a registry or a pharmacist.

| Matched pairs | First 3, KD-style | First 3, composite | First 5, KD-style | First 5, composite |
|---|---:|---:|---:|---:|
| R1 flags | 2.5 | 2 | 4 | 4 |
| R2 flags | 2.5 | 1 | 3 | 3 |
| R3 flags | 1.5 | 3 | 3 | 4 |
| Majority flags | 2.5 | 2 | 4 | 4 |
| Unanimous flags | 1 | 1 | 1 | 2 |

The third KD-style slot is a tie between `toy-03` and `toy-04`. R3 flagged only the latter. Each pair has a one-half chance of taking that slot, so this tie contributes half a flag to the expected count. The composite places `toy-04` second. Only R3 flagged it, so it counts for R3 even though it falls outside the majority.

## Input and cohorts

Supply one row per pair. The required columns are `pair_id` (unique and nonempty), `R1`, `R2` and `R3`. Each remaining column must contain one finite score per pair. Higher scores rank first. Use `1` for a flag, `0` for a dismissal, `2` for a request to discuss, and an empty field for a missing vote. Store any confidential input outside the repository.

| Cohort | Eligible pairs | What counts as a flag |
|---|---|---|
| `matched` | Three definite votes | Each reviewer’s own vote, at least two flags for majority, or three flags for unanimous |
| `complete` | Three responses with at least two matching definite votes | At least two flags. A discussion response can accompany a definite majority |
| `available` | Any pair with a definite vote from the reviewer in that row | That reviewer’s flag. Add `--include-available` to request these results |

A pair with two flags and a missing response stays outside the complete and matched cohorts. A flag, a dismissal and a discussion request leave the majority unresolved. No vote is imputed. For unanimous retrieval, a mixed vote stays in the ranked list and contributes zero unanimous flags.

## Reading the output

The command prints one CSV row per cohort, reference and method. Compare methods **within the same cohort and reference**. A larger number of available votes can change the set of pairs. A unanimous flag also counts for each individual and the majority, so adding rows would count the same pair repeatedly.

- `n` is the number of eligible pairs and `flags` is the number of positives under that reference.
- `AP` is average precision. Process equal scores together, from highest to lowest. At each distinct score, multiply precision so far by the fraction of all flags added at that score. Sum the products. An empty AP field means there were no flags.
- `hits_at_k` is the expected number of flags in the first *k* pairs. When a tie crosses the boundary, multiply the remaining places by the fraction flagged in the tied group. An empty field means fewer than *k* pairs were eligible. Default budgets are 100 and 500.

With the package on the Python path, the same calculation is available in code.

```python
from binisaya_similarity.metrics import evaluate, read_rankings

rows = read_rankings("examples/toy_rankings.csv")
for result in evaluate(rows, budgets=[3, 5]):
    if result["cohort"] == "matched" and result["reference"] == "R3":
        print(result["method"], result["hits_at_3"])
```

These measures describe retrieval of recorded concerns. They do not measure actual dispensing errors or what listeners hear.
