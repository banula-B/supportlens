import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"src"))
from compare_codes import evaluate, rerank


class CodeTests(unittest.TestCase):
    def check(self, text, reason, index=None):
        order = ["a", "b", "c"]
        result, actual = rerank(text, order, index or {"DOC-413": {"b"}})
        self.assertEqual(actual, reason)
        self.assertEqual(result, ["b", "a", "c"] if reason == "matched" else order)
        self.assertEqual(order, ["a", "b", "c"])

    def test_exact(self):
        self.check("doc-413! DOC-413", "matched")

    def test_partial(self):
        self.check("DOC-4130", "absent")

    def test_unknown(self):
        self.check("DOC-999", "unknown")

    def test_conflict(self):
        self.check("DOC-413 or DOC-999?", "multiple")

    def test_negation(self):
        self.check("Not DOC-413", "context")

    def test_duplicate_sources(self):
        self.check("DOC-413", "ambiguous", {"DOC-413": {"a", "b"}})

    def test_missing_candidate(self):
        self.check("DOC-413", "outside_candidates", {"DOC-413": {"x"}})

    def test_pilot(self):
        s = evaluate()["summary"]
        self.assertEqual(s["changed_top"], ["N03"])
        self.assertEqual(s["after"], {"hit_at_1": 19, "hit_at_3": 21})
        self.assertEqual(s["excluded"], 8)
