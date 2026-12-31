import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from compare_weights import REFERENCE, evaluate, fuse


class WeightTests(unittest.TestCase):
    ranks = {"bm25": ["b", "a"], "semantic": ["a", "b"]}

    def test_equal_tie(self):
        self.assertEqual(fuse(self.ranks, 50), ["a", "b"])

    def test_zero_weight(self):
        self.assertEqual(fuse({"bm25": ["x"], "semantic": []}, 0), [])

    def test_preference(self):
        self.assertEqual(fuse(self.ranks, 75)[0], "b")
        self.assertEqual(fuse(self.ranks, 25)[0], "a")

    def test_invalid(self):
        with self.assertRaises(ValueError):
            fuse(self.ranks, -1)

    def test_baseline_guard(self):
        with self.assertRaisesRegex(ValueError, "Baseline mismatch"):
            evaluate([dict(id="X", rankings=dict(self.ranks, rrf=["b","a"]))])

    def test_reference(self):
        result = evaluate(json.loads(REFERENCE.read_text(encoding="utf8")))
        self.assertEqual((result["total"], result["excluded"]), (21, 8))
        self.assertEqual(result["bm25_percent"][50]["hits"], 18)
        self.assertEqual(result["bm25_percent"][25]["lost"], ["N05"])
