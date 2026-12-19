"""Offline regression tests using invented names and hand-supplied readings."""

import copy
import json
import math
from pathlib import Path
import unittest

from binisaya_similarity.normalization import normalize_name, numeric_penalty
from binisaya_similarity.scoring import score_pair
from binisaya_similarity.similarity import (
    bi_sim,
    editex_similarity,
    prefix_similarity,
    stress_similarity,
)


class ScoringTests(unittest.TestCase):
    def setUp(self):
        source = Path(__file__).resolve().parents[1] / "examples" / "pair.json"
        pair = json.loads(source.read_text(encoding="utf-8"))
        self.left, self.right = pair["left"], pair["right"]

    def test_example(self):
        result = score_pair(self.left, self.right)
        self.assertEqual(result["cebuano_score"], 0.956786)
        self.assertEqual(result["orthographic"], 0.678571)
        self.assertEqual(result["kd_style"], 0.569494)
        self.assertEqual(result["noprefix_eng"], 0.759325)
        self.assertEqual(result["selected_paths"], [1, 0])
        self.assertEqual(result["path_adjusted_phonetic_similarity"], 0.97)
        self.assertEqual(result["stress_similarity"], 1.0)
        # Although selected phones match, Editex uses the original letters.
        self.assertEqual(result["cebuano_editex_similarity"], 0.857143)

    def test_score_symmetry(self):
        forward = score_pair(self.left, self.right)
        reverse = score_pair(self.right, self.left)
        self.assertEqual(forward.pop("selected_paths"), reverse.pop("selected_paths")[::-1])
        self.assertEqual(forward, reverse)

    def test_path_tie_uses_first_without_mutation(self):
        self.right["paths"] *= 2
        before = copy.deepcopy(self.right)
        result = score_pair(self.right, self.right)
        self.assertEqual(self.right, before)
        self.assertEqual(result["selected_paths"], [0, 0])
        for key in ["cebuano_score", "kd_style", "noprefix_eng", "orthographic"]:
            self.assertEqual(result[key], 1.0)

    def test_cost_applies_only_to_sound(self):
        first = score_pair(self.left, self.right)
        self.left["paths"][1]["cost"] = 0.07
        second = score_pair(self.left, self.right)
        self.assertAlmostEqual(first["cebuano_score"] - second["cebuano_score"], 0.01)
        self.assertEqual(first["kd_style"], second["kd_style"])
        self.assertEqual(first["cebuano_editex_similarity"], second["cebuano_editex_similarity"])

    def test_no_extra_credit_for_single_syllable(self):
        self.left["paths"] = [{"syllables": ["fol"], "phonemes": ["F", "OW", "L"], "cost": 0}]
        result = score_pair(self.left, self.right)
        self.assertIsNone(result["stress_similarity"])
        components = ["path_adjusted_phonetic_similarity", "cebuano_editex_similarity",
                      "syllable_shape_similarity"]
        mean = sum(result[name] for name in components) / 3
        self.assertAlmostEqual(mean, result["cebuano_score"], delta=0.000001)
        self.assertEqual(stress_similarity(0, 2, 1, 3), 0.5)

    def test_normalization_and_editex(self):
        self.assertEqual(normalize_name("Fólu-vem 2"), "foluvem2")
        self.assertEqual(prefix_similarity("fol", "fola"), 0.75)
        self.assertEqual(bi_sim("fa", "pa"), 0.25)
        self.assertEqual(editex_similarity("pa", "fa"), 0.75)
        self.assertEqual(editex_similarity("ph", "pha"), 1 - 1 / 6)
        self.assertEqual(editex_similarity("pa", "pha"), 1 - 2 / 6)

    def test_numeric_penalty(self):
        self.assertEqual(numeric_penalty("Foluvem 1", "Foluvem 1"), 0.0)
        self.assertEqual(numeric_penalty("Foluvem 1", "Foluvem 2"), 0.18)
        self.assertEqual(numeric_penalty("Foluvem 1", "Foluvems 2"), 0.1)
        self.assertEqual(numeric_penalty("Foluvem 1", "Xyx 2"), 0.0)
        self.left["name"], self.right["name"] = "Foluvem 1", "Foluvem 2"
        result = score_pair(self.left, self.right)
        self.assertAlmostEqual(result["cebuano_sound_score"] - result["cebuano_score"], 0.18)

    def test_reject_incomplete_profiles(self):
        for invalid in [None, {}, {"name": "123"}, {"name": "  "},
                        {**self.left, "paths": []}, {**self.left, "english_phonemes": "F OW"}]:
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                score_pair(invalid, self.right)

    def test_reject_invalid_readings(self):
        for patch in [{"cost": 0.1}, {"cost": -1}, {"cost": False}, {"cost": math.nan},
                      {"stress_index": 2}, {"phonemes": ["UNK"]}, {"syllables": []}]:
            new = copy.deepcopy(self.left)
            new["paths"][1].update(patch)
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                score_pair(new, self.right)
        self.left["paths"][0]["cost"] = 0.01
        with self.assertRaisesRegex(ValueError, "must be zero"):
            score_pair(self.left, self.right)


if __name__ == "__main__":
    unittest.main()
