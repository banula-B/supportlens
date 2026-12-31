import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from compare_ties import choose, compare


class TieTests(unittest.TestCase):
    def test_only_tied_candidates(self):
        row = {"scores": [1, 1, .9], "rankings": {"rrf": list("abc"), "bm25": list("cba")}}
        self.assertEqual(choose(row, "bm25"), "b")

    def test_missing_rank(self):
        row = {"scores": [1, 1], "rankings": {"rrf": list("ab"), "bm25": []}}
        self.assertEqual(choose(row, "bm25"), "a")

    def test_reference(self):
        rows = json.loads((ROOT/"evaluation/pilot_reference/details.json").read_text(encoding="utf8"))
        report = compare(rows)
        self.assertEqual(report["id"]["total"], 21)
        self.assertEqual([report[m]["hits"] for m in ("id","bm25","semantic")], [18,17,17])
        self.assertEqual(report["semantic"]["lost"], ["N05"])
