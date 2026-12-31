"""Replay top-score ties from a Phase 1 details.json without model calls."""
import argparse
import json
from pathlib import Path


def choose(row, method):
    scores = row["scores"]
    ids = row["rankings"]["rrf"]
    if len(ids) != len(scores) or not ids:
        raise ValueError(f"Invalid ranking for {row['id']}")
    tied = {doc for doc, score in zip(ids, scores) if score == max(scores)}
    if method == "id":
        return min(tied)
    return next((doc for doc in row["rankings"][method] if doc in tied), min(tied))


def compare(rows):
    eligible = [r for r in rows if r["gold"]]
    baseline = [choose(r, "id") for r in eligible]
    if baseline != [r["rankings"]["rrf"][0] for r in eligible]:
        raise ValueError("Input does not reproduce the original ID tie rule")
    report = {}
    for method in ("id", "bm25", "semantic"):
        wins, losses, hits = [], [], 0
        for row, old in zip(eligible, baseline):
            new = choose(row, method)
            hits += new == row["gold"]
            if new != old:
                if new == row["gold"]:
                    wins.append(row["id"])
                elif old == row["gold"]:
                    losses.append(row["id"])
        report[method] = dict(hits=hits, total=len(eligible), gained=wins, lost=losses)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    default = Path(__file__).resolve().parents[1]/"evaluation/pilot_reference/details.json"
    parser.add_argument("details", nargs="?", type=Path, default=default)
    print(json.dumps(compare(json.loads(parser.parse_args().details.read_text(encoding="utf8"))), indent=2))
