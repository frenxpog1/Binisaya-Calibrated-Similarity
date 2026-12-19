"""Spelling normalization and adjustment for differing numeric tokens."""

from __future__ import annotations

import re
import unicodedata
from functools import lru_cache


@lru_cache(maxsize=131_072)
def normalize_name(value: str) -> str:
    """Normalize for comparison without changing the published display name."""
    text = unicodedata.normalize("NFKD", value or "").casefold()
    text = "".join(character for character in text if not unicodedata.combining(character))
    return re.sub(r"[^a-z0-9]+", "", text)


def numeric_penalty(first: str, second: str) -> float:
    """Preserve the candidate generator's distinct numeric normalization."""
    if numeric_tokens(first) == numeric_tokens(second):
        return 0.0
    left, right = name_without_numbers(first), name_without_numbers(second)
    if not left or not right or jaro_winkler(left, right) < 0.94:
        return 0.0
    return 0.18 if left == right else 0.10


def compact_name(value: str) -> str:
    text = unicodedata.normalize("NFKC", value or "").casefold()
    return re.sub(r"[^a-z0-9]+", "", text)


def numeric_tokens(value: str) -> tuple[str, ...]:
    return tuple(re.findall(r"\d+(?:\.\d+)?", value))


def name_without_numbers(value: str) -> str:
    return re.sub(r"\d+(?:\.\d+)?", "", compact_name(value))


def jaro_similarity(first: str, second: str) -> float:
    if first == second:
        return 1.0
    if not first or not second:
        return 0.0
    match_distance = max(len(first), len(second)) // 2 - 1
    match_distance = max(0, match_distance)
    first_matches = [False] * len(first)
    second_matches = [False] * len(second)
    matches = 0

    for first_index, character in enumerate(first):
        start = max(0, first_index - match_distance)
        end = min(first_index + match_distance + 1, len(second))
        for second_index in range(start, end):
            if second_matches[second_index] or character != second[second_index]:
                continue
            first_matches[first_index] = True
            second_matches[second_index] = True
            matches += 1
            break
    if not matches:
        return 0.0

    first_sequence = [
        first[index] for index, matched in enumerate(first_matches) if matched
    ]
    second_sequence = [
        second[index] for index, matched in enumerate(second_matches) if matched
    ]
    transpositions = sum(
        first_character != second_character
        for first_character, second_character in zip(first_sequence, second_sequence)
    ) / 2
    return (
        matches / len(first)
        + matches / len(second)
        + (matches - transpositions) / matches
    ) / 3


def jaro_winkler(first: str, second: str) -> float:
    jaro = jaro_similarity(first, second)
    prefix = 0
    for first_character, second_character in zip(first, second):
        if first_character != second_character or prefix == 4:
            break
        prefix += 1
    return jaro + prefix * 0.1 * (1 - jaro)
