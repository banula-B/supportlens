"""Replay Phase 1 rankings with different BM25 shares. No inference."""
import argparse
import json
from pathlib import Path

REFERENCE = Path(__file__).resolve().parents[1] / "evaluation/pilot_reference/details.json"


def fuse(rankings, share):
    if not 0 <= share <= 100:
        raise ValueError("BM25 percentage must be between 0 and 100")
    scores = {}
    for method, weight in (("bm25", share), ("semantic", 100-share)):
        if weight == 0:
            continue
        for rank, doc in enumerate(rankings[method], 1):
            scores[doc] = scores.get(doc, 0) + (weight/100)/(60+rank)
    return sorted(scores, key=lambda doc: (-scores[doc], doc))


def evaluate(rows):
    for row in rows:
        if fuse(row["rankings"], 50) != row["rankings"]["rrf"]:
            raise ValueError(f"Baseline mismatch at {row['id']}")
    cases = [r for r in rows if r["gold"]]
    if not cases:
        raise ValueError("No labeled cases")
    results = {}
    for share in (0, 25, 40, 50, 60, 75, 100):
        gained, lost = [], []
        hits = top3 = disagreements = near = 0
        rr = 0.0
        for r in cases:
            order = fuse(r["rankings"], share)
            gold = r["gold"]
            rank = order.index(gold)+1 if gold in order else None
            hit = rank == 1
            hits += hit
            top3 += int(rank is not None and rank <= 3)
            rr += 1/rank if rank and rank <= 10 else 0
            disagreements += int(hit and bool(r["disagreement"]))
            near += int(hit and r["kind"] == "near")
            if hit != (r["rankings"]["rrf"][:1] == [gold]):
                (gained if hit else lost).append(r["id"])
        results[share] = dict(hits=hits, top3=top3, mrr10=round(rr/len(cases), 4),
                              disagreements=disagreements, near=near, gained=gained, lost=lost)
    return dict(total=len(cases), excluded=len(rows)-len(cases),
                disagreements=sum(bool(r["disagreement"]) for r in cases),
                near=sum(r["kind"] == "near" for r in cases), bm25_percent=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("details", type=Path, nargs="?", default=REFERENCE)
    rows = json.loads(parser.parse_args().details.read_text(encoding="utf8"))
    print(json.dumps(evaluate(rows), indent=2))
