"""Synthetic checks for reviewer-specific ranking and score ties."""

import csv
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from binisaya_similarity.metrics import (
    average_precision,
    evaluate,
    expected_hits,
    main,
    read_rankings,
)

TOY = Path(__file__).resolve().parents[1] / "examples" / "toy_rankings.csv"


class RankingTests(unittest.TestCase):
    def test_truncated_tie_uses_expected_count(self):
        labels = [1, 1, 0, 0]
        scores = [4.0, 2.0, 2.0, 2.0]
        self.assertAlmostEqual(expected_hits(labels, scores, 2), 1 + 1 / 3)
        self.assertAlmostEqual(expected_hits(labels, scores, 3), 1 + 2 / 3)
        self.assertEqual(expected_hits(labels, scores, 4), 2)
        self.assertEqual(expected_hits(labels, scores, 0), 0)
        self.assertIsNone(expected_hits(labels, scores, 5))

    def test_precision_at_distinct_thresholds(self):
        # Precision goes from 1 to 1/2, with half the flags at each threshold.
        self.assertEqual(average_precision([1, 0, 1, 0], [4, 2, 2, 2]), 0.75)
        self.assertEqual(average_precision([0, 0, 1, 1], [2, 2, 2, 4]), 0.75)
        self.assertEqual(average_precision([1, 0, 0, 0], [2] * 4), 0.25)
        self.assertIsNone(average_precision([0, 0], [4, 2]))

    def test_invalid_metrics(self):
        for labels, scores in [([0], []), ([2], [1]), ([1], [float("nan")])]:
            with self.assertRaises(ValueError):
                average_precision(labels, scores)
        for k in [-1, 1.5]:
            with self.assertRaises(ValueError):
                expected_hits([0], [1], k)


class EvaluationTests(unittest.TestCase):
    def test_example(self):
        results = evaluate(read_rankings(TOY), [3, 5], include_available=True)
        table = {(row["cohort"], row["reference"], row["method"]): row for row in results}
        self.assertEqual(len(table), 18)
        self.assertEqual(table["matched", "R3", "kd_style"]["hits_at_3"], 1.5)
        self.assertEqual(table["matched", "R3", "composite"]["hits_at_3"], 3)
        self.assertEqual(table["matched", "unanimous", "composite"]["n"], 8)
        self.assertEqual(table["matched", "unanimous", "composite"]["hits_at_5"], 2)
        self.assertEqual(table["matched", "majority", "kd_style"]["flags"], 5)
        self.assertEqual(table["complete", "majority", "kd_style"]["flags"], 6)
        self.assertEqual(table["available", "R1", "kd_style"]["n"], 10)
        self.assertEqual(table["available", "R3", "kd_style"]["n"], 9)

    def test_individual_flags_are_not_subject_to_a_vote_threshold(self):
        only_r3 = {"pair_id": "single", "R1": "0", "R2": "0", "R3": "1", "model": "1"}
        rows = evaluate([only_r3], [1])
        for row in rows:
            self.assertEqual(row["hits_at_1"], int(row["reference"] == "R3"))

    def test_unresolved_discussion_and_missing_vote(self):
        rows = [
            dict(pair_id="A", R1="1", R2="0", R3="2", model="1"),
            dict(pair_id="B", R1="1", R2="1", R3="", model="1"),
            dict(pair_id="C", R1="0", R2="2", R3="0", model="1"),
        ]
        self.assertEqual(evaluate(rows, [1]), [
            dict(cohort="complete", reference="majority", method="model",
                 n=1, flags=0, AP=None, hits_at_1=0)
        ])

    def test_invalid_csv(self):
        header = "pair_id,R1,R2,R3,model\n"
        cases = [
            header + "A,1,0,0,0.5\nA,1,0,0,0.6",
            header + "B,1,0,0,inf",
            header + "A,maybe,0,0,0.5",
            header + "A,1,0,0,0.5,0.6",
            header + "A,1,0,0",
            header + ",1,0,0,0.5",
            "pair_id,R1,R2,R2,model\nA,1,0,0,0.5",
            "pair_id,R1,R2,R3\nA,1,0,0",
        ]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "test.csv"
            for case in cases:
                with self.subTest(case=case):
                    path.write_text(case, encoding="utf-8")
                    with self.assertRaises(ValueError):
                        evaluate(read_rankings(path))

    def test_command_line_emits_only_aggregate_rows(self):
        stream = io.StringIO()
        argv = ["metrics", str(TOY), "--budgets", "3", "5"]
        with patch("sys.argv", argv), redirect_stdout(stream):
            main()
        reader = csv.DictReader(io.StringIO(stream.getvalue()))
        self.assertEqual(reader.fieldnames, [
            "cohort", "reference", "method", "n", "flags", "AP", "hits_at_3", "hits_at_5"
        ])
        self.assertEqual(len(list(reader)), 12)


if __name__ == "__main__":
    unittest.main()
