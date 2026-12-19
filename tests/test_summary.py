"""Keep aggregate results and the derived illustration in sync."""
import csv
import unittest
from xml.etree import ElementTree

from tools.plot_results import BASE, render


class SummaryTests(unittest.TestCase):
    def test_aggregate_consistency(self):
        with (BASE / "december-2026.csv").open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 12)
        for row in rows:
            self.assertLessEqual(0, float(row["AP"]))
            self.assertLessEqual(float(row["AP"]), 1)
            self.assertLessEqual(int(row["hits_at_100"]), int(row["hits_at_500"]))
            self.assertLessEqual(int(row["hits_at_500"]), int(row["flags"]))
            self.assertLessEqual(int(row["flags"]), int(row["n"]))
        for method in ["kd_style", "composite"]:
            by_ref = {r["reference"]: r for r in rows if r["method"] == method and r["cohort"] == "matched"}
            self.assertEqual(set(by_ref), {"R1", "R2", "R3", "majority", "unanimous"})
            for field in ["hits_at_100", "hits_at_500", "flags"]:
                self.assertLessEqual(int(by_ref["unanimous"][field]), int(by_ref["majority"][field]))
                for reviewer in ("R1", "R2", "R3"):
                    self.assertLessEqual(int(by_ref["unanimous"][field]), int(by_ref[reviewer][field]))

    def test_plot_matches_aggregates(self):
        chart = (BASE / "review-limits.svg").read_text(encoding="utf-8")
        ElementTree.fromstring(chart)
        self.assertEqual(chart, render())
