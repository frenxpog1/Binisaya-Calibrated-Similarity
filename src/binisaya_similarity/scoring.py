"""Compare the same two supplied profiles with several fixed ranking rules."""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from itertools import product
from pathlib import Path

from .normalization import normalize_name, numeric_penalty
from .similarity import (
    aline_similarity,
    arpabet_to_aline,
    bi_sim,
    editex_similarity,
    normalized_edit_similarity,
    prefix_similarity,
    stress_similarity,
    syllable_similarity,
)


@dataclass(frozen=True)
class Reading:
    phones: tuple[str, ...]
    syllables: tuple[str, ...]
    cost: float


@dataclass(frozen=True)
class Profile:
    name: str
    english: tuple[str, ...]
    paths: tuple[Reading, ...]


def _tokens(values: object, label: str) -> tuple[str, ...]:
    if not isinstance(values, (list, tuple)) or not values:
        raise ValueError(f"{label} must be a nonempty list")
    if not all(isinstance(value, str) and value.strip() for value in values):
        raise ValueError(f"{label} must contain nonempty strings")
    return tuple(values)


def _profile(data: dict, side: str) -> Profile:
    if not isinstance(data, dict):
        raise ValueError(f"{side} must be an object")
    name = data.get("name")
    if not isinstance(name, str) or not any(c.isalpha() for c in normalize_name(name)):
        raise ValueError(f"{side}.name must contain letters after normalization")
    english = _tokens(data.get("english_phonemes"), f"{side}.english_phonemes")
    arpabet_to_aline(english)
    paths = data.get("paths")
    if not isinstance(paths, (list, tuple)) or not paths:
        raise ValueError(f"{side}.paths must contain at least one reading")
    readings = []
    for i, path in enumerate(paths):
        label = f"{side}.paths[{i}]"
        if not isinstance(path, dict):
            raise ValueError(f"{label} must be an object")
        phones = _tokens(path.get("phonemes"), f"{label}.phonemes")
        arpabet_to_aline(phones)
        syllables = _tokens(path.get("syllables"), f"{label}.syllables")
        if "stress_index" in path and path["stress_index"] != max(len(syllables) - 2, 0):
            raise ValueError(f"{label}.stress_index conflicts with the penultimate rule")
        cost = path.get("cost")
        if type(cost) not in (int, float) or not 0 <= cost <= 0.075:
            raise ValueError(f"{label}.cost must be a number in [0, 0.075]")
        if i == 0 and cost != 0:
            raise ValueError(f"{label}.cost must be zero for the first reading")
        readings.append(Reading(phones, syllables, cost))
    return Profile(name, english, tuple(readings))


def _features(a: Reading, b: Reading, editex: float) -> dict:
    raw = aline_similarity(a.phones, b.phones)
    penalty = a.cost + b.cost
    adjusted = max(0.0, raw - penalty)
    syllables = syllable_similarity(a.syllables, b.syllables)
    m, n = len(a.syllables), len(b.syllables)
    proxy = stress_similarity(max(m - 2, 0), m, max(n - 2, 0), n)
    terms = [adjusted, editex, syllables]
    if proxy is not None:
        terms.append(proxy)
    return {
        "cebuano_sound_score": sum(terms) / len(terms),
        "raw_phonetic_similarity": raw,
        "pronunciation_path_cost_penalty": penalty,
        "path_adjusted_phonetic_similarity": adjusted,
        "cebuano_editex_similarity": editex,
        "syllable_shape_similarity": syllables,
        "stress_similarity": proxy,
    }


def score_pair(left: dict, right: dict) -> dict:
    """Return six-decimal scores and the winning zero-based path indices.

    Supply one English reading and one or more candidate readings per name.
    See docs/SCORING.md for the input contract and interpretation.
    """
    a, b = _profile(left, "left"), _profile(right, "right")
    x, y = normalize_name(a.name), normalize_name(b.name)
    edit = normalized_edit_similarity(x, y)
    bigram = bi_sim(x, y)
    prefix = prefix_similarity(x, y)
    # The English component is rounded before combination in the paper.
    english = round(aline_similarity(a.english, b.english), 6)
    first = round(aline_similarity(a.paths[0].phones, b.paths[0].phones), 6)
    editex = editex_similarity(x, y)

    # The path comparison uses unrounded feature scores. max keeps the
    # earliest path combination when several have the same score.
    options = (
        (i, j, _features(path_a, path_b, editex))
        for (i, path_a), (j, path_b) in product(enumerate(a.paths), enumerate(b.paths))
    )
    i, j, best = max(options, key=lambda item: item[2]["cebuano_sound_score"])
    rounded = {k: round(v, 6) if v is not None else None for k, v in best.items()}
    penalty = numeric_penalty(a.name, b.name)
    return {
        "cebuano_score": round(max(0.0, rounded["cebuano_sound_score"] - penalty), 6),
        "kd_style": round((prefix + edit + bigram + english) / 4, 6),
        "noprefix_eng": round((edit + bigram + english) / 3, 6),
        "kd_first_litok": round((prefix + edit + bigram + first) / 4, 6),
        "orthographic": round((edit + bigram) / 2, 6),
        "selected_paths": [i, j],
        "numeric_penalty": penalty,
        "english_phonetic_similarity": english,
        "aligned_first_readings": first,
        "normalized_edit": round(edit, 6),
        "bi_sim": round(bigram, 6),
        "prefix": round(prefix, 6),
        **rounded,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pair", type=Path, help="UTF-8 JSON containing left and right profiles")
    args = parser.parse_args()
    try:
        data = json.loads(args.pair.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or set(data) != {"left", "right"}:
            raise ValueError("Expected an object containing left and right profiles")
        scores = score_pair(data["left"], data["right"])
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(scores, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
