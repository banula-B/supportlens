import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from retrieval_pilot import inspect_case, summarize, load_cases


def row(gold):
    fused = [dict(document={"id": i}, score=0.03, bm25_rank=a, semantic_rank=b)
             for i, a, b in [("a", 2, 1), ("b", 1, 2)]]
    return inspect_case(dict(kind="near", gold=gold), fused)


class PilotTests(unittest.TestCase):
    def test_labels(self):
        docs = json.loads((ROOT/"data/documents.json").read_text(encoding="utf8"))
        cases = load_cases({d["id"] for d in docs})
        self.assertEqual(len(cases), 29)
        self.assertEqual(len({c["question"] for c in cases}), 29)

    def test_tie(self):
        r = row("b")
        self.assertTrue(r["top_tie"])
        self.assertEqual(r["rankings"]["bm25"], ["b", "a"])
        self.assertEqual(r["gold_rank"]["rrf"], 2)

    def test_paired_outcomes(self):
        s = summarize([row("b"), row("a")])["disagreements"]
        self.assertEqual(s["bm25"]["rrf_losses"], 1)
        self.assertEqual(s["bm25"]["rrf_wins"], 1)
        self.assertEqual(s["rrf"]["mrr10"], .75)
        self.assertEqual(s["semantic"]["recall5"], 1)

    def test_no_gold(self):
        self.assertEqual(summarize([row("")])["all"], {"n": 0})

    def test_empty(self):
        s = summarize([inspect_case(dict(kind="control", gold="a"), [])])
        self.assertEqual(s["missing_top"], 1)
        self.assertEqual(s["all"]["bm25"]["mrr10"], 0)
        self.assertEqual(s["disagreements"]["n"], 0)
