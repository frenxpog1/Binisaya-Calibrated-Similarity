# Score one pair

The scoring module starts with supplied pronunciations. It can compare two spellings, select a pair of readings and explain the score without a database, API key or corpus download. The example names **Foluvem** and **Polubem** are invented for this walkthrough. The scores measure similarity. They cannot estimate the probability of an error.

## Run the example

From the repository root, use Python 3.10 or later. These commands create a virtual environment on macOS or Linux, install the dependency and run the example.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-scorer.txt
PYTHONPATH=src python -m binisaya_similarity.scoring examples/pair.json
PYTHONPATH=src python -m unittest discover -s tests -p 'test_scor*.py'
```

The initial installation needs a package index or a local wheel cache. Scoring and tests run offline after installation. PowerShell users can select the virtual environment Python directly.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-scorer.txt
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m binisaya_similarity.scoring examples\pair.json
```

## Read the output

The [example](../examples/pair.json) gives Foluvem two possible readings. The second reading substitutes *p* for *f* and *b* for *v*, producing the same sound sequence as the supplied reading of Polubem. Its cost of 0.03 reduces the alignment from 1 to 0.97. Editex still sees the original spellings. The two readings have the same syllables and syllable count, so both syllable features receive full credit.

| Output | Example | Interpretation |
| --- | ---: | --- |
| `selected_paths` | `[1, 0]` | Second left reading and first right reading, using zero-based indices |
| `cebuano_score` | 0.956786 | Mean of 0.97, 0.857143, 1 and 1, with no numeric penalty |
| `orthographic` | 0.678571 | Mean of normalized edit similarity and BI-SIM |
| `kd_style` | 0.569494 | Equal weights for edit similarity, BI-SIM, shared prefix and English alignment |
| `noprefix_eng` | 0.759325 | Mean of the three remaining English baseline features after omitting prefix |
| `kd_first_litok` | 0.569494 | KD-style with the first supplied candidate reading from each profile |

This example illustrates the arithmetic. The input readings were chosen to demonstrate the path search. It provides no evidence of performance on a population of names.

## Supply your own readings

Each input file contains `left` and `right` profiles. The Python API accepts the same two profiles directly.

```python
import json
from pathlib import Path

from binisaya_similarity.scoring import score_pair

pair = json.loads(Path("examples/pair.json").read_text(encoding="utf-8"))
scores = score_pair(pair["left"], pair["right"])
print(scores["cebuano_score"])
```

| Field | Required input |
| --- | --- |
| `name` | Original spelling. The normalized name must contain a letter from a to z. |
| `english_phonemes` | One sequence of English ARPABET tokens, such as `["F", "OW1"]`. |
| `paths` | A nonempty list of candidate readings, with the default reading first. |
| `paths[].phonemes` | A nonempty ARPABET token list. The [conversion table](../src/binisaya_similarity/similarity.py) defines supported phones. |
| `paths[].syllables` | A nonempty ordered list of respelled syllables. Use the lowercase strings produced by your reading system. |
| `paths[].cost` | Zero for the first reading. For alternatives the study used `0.075 × (1 − weight)` with weights in [0, 1]. |

The optional `stress_index` must equal `max(0, syllable_count - 2)`. The scorer derives this index from the syllable count. Unknown phones, empty readings and invalid costs cause an error. English ARPABET stress digits are stripped before alignment.

To adapt a Litok export, use the ordered reading records for each exact name as `paths`. Supply the separate English baseline phones as `english_phonemes`. The study used CMUdict plus g2p-en for that baseline. The starting sequence inside the Litok export can differ. This package omits the upstream pronunciation generators and the private study inputs.

## Follow the computation

1. Normalize both original names by case folding, removing accents and retaining ASCII letters and digits. Editex compares the letters only. The shared prefix divides the matching initial length by the longer name length.
2. Align each pair of candidate readings using NLTK's ALINE segment costs. Scale the local alignment by the mean of the two self-alignment scores and clip to [0, 1]. Subtract both reading costs and floor the result at zero.
3. Compare the ordered syllables using edit distance with partial credit for similar respellings. The stress proxy compares the relative positions of the assumed penultimate syllables. It depends on counts and cannot measure a speaker's actual stress. If either name has one syllable, the proxy is `null` and the other three terms share equal weight.
4. Average adjusted alignment, Editex, syllable similarity and the proxy when defined. Keep the first combination with the largest unrounded mean. Round its score to six places.
5. If number tokens differ, compare the remaining name bases. Identical nonempty bases incur a penalty of 0.18. Other nonempty bases with Jaro–Winkler similarity of at least 0.94 incur 0.10. Subtract the penalty and floor the final score at zero.

The comparison follows the study's rounding conventions. In the KD-style calculation, round the English alignment to six places before averaging it with unrounded spelling features. The implementation is a local adaptation of [Kondrak and Dorr (2006)](https://doi.org/10.1016/j.artmed.2005.07.005). See also [ALINE](https://aclanthology.org/A00-2038/), [NLTK's ALINE implementation](https://www.nltk.org/_modules/nltk/metrics/aline.html) and [Editex](https://doi.org/10.1145/243199.243258).

## Scope of verification

The study team’s archived English phones and ordered Litok profiles were used to check this scoring implementation on 20,000 pairs covering 355,265 combinations of readings. Sixteen saved score fields matched for every pair at the stored precision. Those checks covered the composite, English baseline, spelling, prefix removal, first-reading substitution and component values.

The check starts **after** pronunciation generation. It establishes agreement with the saved scoring calculations. It cannot establish that generated readings match actual speech. Only synthetic inputs are included here. The public tests exercise scoring behavior without access to the private data.
