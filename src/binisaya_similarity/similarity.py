"""Reusable orthographic, phonetic, syllabic, and prosodic similarity measures."""

from __future__ import annotations

from functools import lru_cache
import re

from nltk.metrics.aline import sigma_exp, sigma_skip, sigma_sub


FILLER_PHONEMES = frozenset({"a", "i", "u", "h", "ʔ"})
SIMILAR_PHONEMES = {
    frozenset(("f", "p")): 0.18,
    frozenset(("v", "b")): 0.18,
    frozenset(("z", "s")): 0.20,
    frozenset(("ʃ", "s")): 0.22,
    frozenset(("θ", "t")): 0.22,
    frozenset(("dʒ", "g")): 0.25,
    frozenset(("dʒ", "j")): 0.18,
    frozenset(("k", "g")): 0.40,
    frozenset(("ɾ", "d")): 0.38,
    frozenset(("ɾ", "r")): 0.05,
    frozenset(("e", "i")): 0.28,
    frozenset(("o", "u")): 0.28,
    frozenset(("a", "e")): 0.48,
    frozenset(("a", "o")): 0.52,
}


def prefix_similarity(first: str, second: str) -> float:
    """Kondrak-Dorr PREFIX divides shared initial length by longer name length."""
    if not first and not second:
        return 1.0
    longer = max(len(first), len(second))
    if not longer:
        return 1.0
    shared = 0
    for left, right in zip(first, second):
        if left != right:
            break
        shared += 1
    return shared / longer


def bi_sim(first: str, second: str) -> float:
    """Kondrak-Dorr BI-SIM (2006).

    The recurrence is a weighted longest common subsequence over overlapping
    bigrams.  One initial symbol is prepended, crossing links are forbidden,
    corresponding bigram positions receive 0, 0.5, or 1 similarity, and the
    result is normalized by the longer original string.
    """
    if not first and not second:
        return 1.0
    if not first or not second:
        return 0.0

    def bigrams(value: str) -> list[tuple[str, str]]:
        # A distinct symbol per initial letter reproduces the paper's rule:
        # the prepended symbols match exactly when the initial letters match.
        symbols = [f"^{value[0]}", *value]
        return list(zip(symbols, symbols[1:]))

    left = bigrams(first)
    right = bigrams(second)
    previous = [0.0] * (len(right) + 1)
    for left_bigram in left:
        current = [0.0]
        for index, right_bigram in enumerate(right, start=1):
            positional_similarity = sum(
                a == b for a, b in zip(left_bigram, right_bigram)
            ) / 2
            current.append(max(
                previous[index],
                current[index - 1],
                previous[index - 1] + positional_similarity,
            ))
        previous = current
    return previous[-1] / max(len(first), len(second))


def normalized_edit_similarity(first: str, second: str) -> float:
    """Normalized Levenshtein similarity used by Kondrak and Dorr."""
    if first == second:
        return 1.0
    if not first or not second:
        return 0.0
    if len(first) < len(second):
        first, second = second, first
    previous = list(range(len(second) + 1))
    for left_index, left in enumerate(first, start=1):
        current = [left_index]
        for right_index, right in enumerate(second, start=1):
            current.append(min(
                current[-1] + 1,
                previous[right_index] + 1,
                previous[right_index - 1] + (left != right),
            ))
        previous = current
    return max(0.0, 1.0 - previous[-1] / max(len(first), len(second)))


_ARPABET_TO_ALINE = {
    "AA": ("ɑ",), "AE": ("æ",), "AH": ("ə",), "AO": ("ɔ",),
    "AW": ("a", "ʊ"), "AY": ("a", "i"), "EH": ("ɛ",),
    "ER": ("ɜ", "ɹ"), "EY": ("e", "i"), "IH": ("i",),
    "IY": ("i",), "OW": ("o", "ʊ"), "OY": ("ɔ", "i"),
    "UH": ("ʊ",), "UW": ("u",), "B": ("b",), "CH": ("t", "ʃ"),
    "D": ("d",), "DH": ("ð",), "F": ("f",), "G": ("g",),
    "HH": ("h",), "JH": ("d", "ʒ"), "K": ("k",), "L": ("l",),
    "M": ("m",), "N": ("n",), "NG": ("ŋ",), "P": ("p",),
    "R": ("ɹ",), "S": ("s",), "SH": ("ʃ",), "T": ("t",),
    "TH": ("θ",), "V": ("v",), "W": ("w",), "Y": ("j",),
    "Z": ("z",), "ZH": ("ʒ",),
}


@lru_cache(maxsize=65_536)
def arpabet_to_aline(phonemes: tuple[str, ...]) -> tuple[str, ...]:
    """Convert stressed ARPABET tokens to NLTK ALINE's IPA inventory."""
    converted: list[str] = []
    for phoneme in phonemes:
        base = re.sub(r"[012]$", "", phoneme.upper())
        if base not in _ARPABET_TO_ALINE:
            raise ValueError(f"Unsupported ARPABET token for ALINE: {phoneme!r}")
        converted.extend(_ARPABET_TO_ALINE[base])
    return tuple(converted)


@lru_cache(maxsize=None)
def _aline_skip(segment: str) -> float:
    return sigma_skip(segment)


@lru_cache(maxsize=None)
def _aline_sub(first: str, second: str) -> float:
    return sigma_sub(first, second)


@lru_cache(maxsize=None)
def _aline_exp(single: str, pair: tuple[str, str]) -> float:
    return sigma_exp(single, pair)


@lru_cache(maxsize=131_072)
def aline_similarity(first: tuple[str, ...], second: tuple[str, ...]) -> float:
    """Kondrak ALINE local-alignment similarity, normalized to ``[0, 1]``.

    Uses the ALINE substitution, skip and expansion costs from NLTK.

    We normalize by both self-alignment scores.

        sim(x, y) = 2 * S(x, y) / (S(x, x) + S(y, y))

    This choice gives identity a value of one despite NLTK's vowel penalty.
    Alternative normalizations define different score scales and must be
    evaluated explicitly rather than described as necessarily incorrect.
    """
    left = arpabet_to_aline(first)
    right = arpabet_to_aline(second)
    if not left and not right:
        return 1.0
    if not left or not right:
        return 0.0
    denominator = _aline_self_score(left) + _aline_self_score(right)
    if denominator <= 0.0:
        return 0.0
    score = 2.0 * _aline_raw(left, right) / denominator
    return float(min(1.0, max(0.0, score)))


@lru_cache(maxsize=131_072)
def _aline_self_score(segments: tuple[str, ...]) -> float:
    """Alignment score of a transcription against itself (the perfect match)."""
    return _aline_raw(segments, segments)


@lru_cache(maxsize=262_144)
def _aline_raw(left: tuple[str, ...], right: tuple[str, ...]) -> float:
    """Unnormalized ALINE local-alignment score over IPA segment tuples."""
    if not left or not right:
        return 0.0
    previous = [0.0] * (len(right) + 1)
    rows_two_back = previous
    best = 0.0
    for left_index in range(1, len(left) + 1):
        current = [0.0]
        for right_index in range(1, len(right) + 1):
            values = [
                previous[right_index] + _aline_skip(left[left_index - 1]),
                current[right_index - 1] + _aline_skip(right[right_index - 1]),
                previous[right_index - 1]
                + _aline_sub(left[left_index - 1], right[right_index - 1]),
                0.0,
            ]
            if left_index > 1:
                values.append(
                    rows_two_back[right_index - 1] + _aline_exp(
                        right[right_index - 1], left[left_index - 2:left_index]
                    )
                )
            if right_index > 1:
                values.append(
                    previous[right_index - 2] + _aline_exp(
                        left[left_index - 1], right[right_index - 2:right_index]
                    )
                )
            current.append(max(values))
            best = max(best, current[-1])
        rows_two_back = previous
        previous = current
    return best


CEBUANO_EDITEX_GROUPS = (
    "a", "ei", "ou", "fp", "vb", "ckq", "sz",
    "d", "t", "g", "j", "l", "r", "m", "n", "h", "w", "x", "y",
)


def _editex_group_cost(first: str, second: str) -> int:
    if first == second:
        return 0
    return 1 if any(first in group and second in group for group in CEBUANO_EDITEX_GROUPS) else 2


def _editex_indel_cost(current: str, previous: str) -> int:
    # Zobel-Dart d(s[i-1], s[i]): the special h/w case uses the
    # PRECEDING character. Our call signature retains current first.
    if current != previous and previous in {"h", "w"}:
        return 1
    return _editex_group_cost(current, previous)


def editex_similarity(first: str, second: str) -> float:
    """Zobel-Dart Editex with declared Cebuano-oriented letter groups."""
    left = re.sub(r"[^a-z]", "", first.casefold())
    right = re.sub(r"[^a-z]", "", second.casefold())
    if left == right:
        return 1.0
    if not left or not right:
        return 0.0
    sentinel = "\0"
    previous = [0]
    for index, character in enumerate(right, start=1):
        prior = right[index - 2] if index > 1 else sentinel
        previous.append(previous[-1] + _editex_indel_cost(character, prior))
    for left_index, left_character in enumerate(left, start=1):
        prior_left = left[left_index - 2] if left_index > 1 else sentinel
        current = [previous[0] + _editex_indel_cost(left_character, prior_left)]
        for right_index, right_character in enumerate(right, start=1):
            prior_right = right[right_index - 2] if right_index > 1 else sentinel
            current.append(min(
                previous[right_index] + _editex_indel_cost(left_character, prior_left),
                current[right_index - 1] + _editex_indel_cost(right_character, prior_right),
                previous[right_index - 1]
                + _editex_group_cost(left_character, right_character),
            ))
        previous = current
    return max(0.0, 1.0 - previous[-1] / (2 * max(len(left), len(right))))


def _substitution_cost(first: str, second: str) -> float:
    if first == second:
        return 0.0
    return SIMILAR_PHONEMES.get(frozenset((first, second)), 1.0)


@lru_cache(maxsize=65_536)
def weighted_phoneme_similarity(
    first: tuple[str, ...], second: tuple[str, ...]
) -> float:
    if not first or not second:
        return 0.0
    previous = [0.0]
    for phoneme in second:
        previous.append(previous[-1] + (0.38 if phoneme in FILLER_PHONEMES else 0.78))
    for left in first:
        insertion = 0.38 if left in FILLER_PHONEMES else 0.78
        current = [previous[0] + insertion]
        for index, right in enumerate(second, start=1):
            deletion = 0.38 if right in FILLER_PHONEMES else 0.78
            current.append(
                min(
                    previous[index] + insertion,
                    current[index - 1] + deletion,
                    previous[index - 1] + _substitution_cost(left, right),
                )
            )
        previous = current
    return max(0.0, 1.0 - previous[-1] / max(len(first), len(second)))


def syllable_similarity(first: tuple[str, ...], second: tuple[str, ...]) -> float:
    if not first or not second:
        return 0.0
    previous = list(range(len(second) + 1))
    for left_index, left in enumerate(first, start=1):
        current = [left_index]
        for right_index, right in enumerate(second, start=1):
            phonetic = weighted_phoneme_similarity(tuple(left), tuple(right))
            current.append(
                min(
                    previous[right_index] + 1,
                    current[right_index - 1] + 1,
                    previous[right_index - 1] + (1 - phonetic),
                )
            )
        previous = current
    return max(0.0, 1.0 - previous[-1] / max(len(first), len(second)))


def stress_similarity(
    first_stress: int,
    first_syllable_count: int,
    second_stress: int,
    second_syllable_count: int,
) -> float | None:
    """Relative stress-position agreement, or ``None`` when it is undefined.

    The study assigns penultimate stress. Exclude this term when either
    name is monosyllabic and average the remaining features.
    """
    if first_syllable_count <= 1 or second_syllable_count <= 1:
        return None
    relative_first = first_stress / (first_syllable_count - 1)
    relative_second = second_stress / (second_syllable_count - 1)
    return max(0.0, 1.0 - abs(relative_first - relative_second))
