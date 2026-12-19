"""Evaluate precomputed rankings against separate reviewers and shared flags."""

from __future__ import annotations

import argparse
import csv
import math
import sys
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path

REVIEWERS = ("R1", "R2", "R3")
REQUIRED = ("pair_id", *REVIEWERS)
VOTES = {"0": 0, "1": 1, "2": 2, "": None}
Row = Mapping[str, str]


def _rank(labels: Iterable[int], scores: Iterable[float], budgets: Sequence[int]):
    """Accumulate precision at distinct thresholds and expected flags at cutoffs."""
    if any(type(k) is not int or k < 0 for k in budgets):
        raise ValueError("Budgets must be nonnegative integers")
    groups = {}
    for label, score in zip(labels, scores, strict=True):
        if label not in (0, 1):
            raise ValueError("Labels must be binary")
        score = float(score)
        if not math.isfinite(score):
            raise ValueError("Scores must be finite")
        size, flags = groups.get(score, (0, 0))
        groups[score] = size + 1, flags + int(label)

    hits = {k: (0.0 if k == 0 else None) for k in budgets}
    n = positives = 0
    contributions = []
    for score in sorted(groups, reverse=True):
        size, flags = groups[score]
        for k in budgets:
            if n < k <= n + size:
                hits[k] = positives + flags * (k - n) / size
        n += size
        positives += flags
        contributions.append(flags * positives / n)

    ap = math.fsum(contributions) / positives if positives else None
    return n, positives, ap, hits


def average_precision(labels: Iterable[int], scores: Iterable[float]) -> float | None:
    """Return threshold-based average precision, undefined without positives."""
    return _rank(labels, scores, ())[2]


def expected_hits(labels: Iterable[int], scores: Iterable[float], budget: int) -> float | None:
    """Count flags in the first budget slots, averaging over ties. None if too few rows."""
    return _rank(labels, scores, (budget,))[3][budget]


def read_rankings(path: str | Path) -> list[dict[str, str]]:
    """Read a UTF-8 CSV with one row per pair. Evaluation validates its values."""
    with open(path, newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream, strict=True)
        headers = reader.fieldnames or []
        if len(headers) != len(set(headers)):
            raise ValueError("Duplicate CSV header")
        return list(reader)


def _targets(votes, include_available):
    """Generate (cohort, reference, binary label) for each eligible comparison."""
    if include_available:
        for reviewer, vote in zip(REVIEWERS, votes):
            if vote in (0, 1):
                yield "available", reviewer, vote
    if None in votes:
        return
    yes = votes.count(1)
    if 2 not in votes:
        for reviewer, vote in zip(REVIEWERS, votes):
            yield "matched", reviewer, vote
        yield "matched", "majority", int(yes >= 2)
        yield "matched", "unanimous", int(yes == 3)
    if yes >= 2 or votes.count(0) >= 2:
        yield "complete", "majority", int(yes >= 2)


def evaluate(
    rows: Iterable[Row], budgets: Sequence[int] = (100, 500), *, include_available=False
) -> list[dict]:
    """Evaluate CSV-style records. Every column outside REQUIRED is a scoring method."""
    if not budgets or len(set(budgets)) != len(budgets):
        raise ValueError("Supply at least one budget and avoid duplicate cutoffs")
    methods = []
    seen = set()
    groups = {}
    for line, row in enumerate(rows, start=2):
        if None in row or None in row.values():
            raise ValueError(f"Row {line} has too many or too few fields")
        if not methods:
            if not set(REQUIRED).issubset(row):
                raise ValueError("Required columns are " + ", ".join(REQUIRED))
            methods = [name for name in row if name not in REQUIRED]
            if not methods or any(not name.strip() for name in methods):
                raise ValueError("Provide at least one named score column")
        if set(row) != set(REQUIRED).union(methods):
            raise ValueError(f"Inconsistent fields in row {line}")
        key = row["pair_id"].strip()
        if not key or key in seen:
            raise ValueError(f"Missing or duplicate pair_id in row {line}")
        seen.add(key)
        try:
            votes = tuple(VOTES[row[r].strip()] for r in REVIEWERS)
        except KeyError:
            raise ValueError(f"Row {line} requires votes of 0, 1, 2 or blank") from None
        try:
            scores = {name: float(row[name]) for name in methods}
            if not all(map(math.isfinite, scores.values())):
                raise ValueError
        except ValueError:
            raise ValueError(f"Row {line} requires a finite score for every method") from None
        for cohort, reference, label in _targets(votes, include_available):
            groups.setdefault((cohort, reference), []).append((label, scores))

    if not groups:
        raise ValueError("No eligible pairs for these comparisons")
    results = []
    for (cohort, reference), entries in sorted(groups.items()):
        labels = [label for label, _ in entries]
        for method in methods:
            scores = (values[method] for _, values in entries)
            n, flags, ap, hits = _rank(labels, scores, budgets)
            results.append({
                "cohort": cohort, "reference": reference, "method": method,
                "n": n, "flags": flags, "AP": ap,
                **{f"hits_at_{k}": hits[k] for k in budgets},
            })
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="CSV with pair_id, R1, R2, R3 and scores")
    parser.add_argument("--budgets", nargs="+", type=int, default=[100, 500])
    parser.add_argument("--include-available", action="store_true",
                        help="Also evaluate each reviewer's own definite responses")
    args = parser.parse_args()
    try:
        results = evaluate(read_rankings(args.input), args.budgets,
                           include_available=args.include_available)
    except (OSError, csv.Error, ValueError) as exc:
        parser.error(str(exc))
    writer = csv.DictWriter(sys.stdout, fieldnames=list(results[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(results)


if __name__ == "__main__":
    main()
