"""Score the existing searchers without invoking a hosted model."""
import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
PILOT = ROOT / "evaluation/pilot.csv"
METHODS = ("bm25", "semantic", "rrf")


def load_cases(ids):
    with PILOT.open(encoding="utf-8-sig", newline="") as f:
        cases = list(csv.DictReader(f))
    seen = set()
    for c in cases:
        kind, gold, other = c["kind"], c["gold"], c["distractor"]
        if (not c["id"] or c["id"] in seen or not c["question"].strip()
                or kind not in {"control", "near", "clarify", "insufficient"}
                or bool(gold) != (kind in {"control", "near"})
                or (gold and gold not in ids)
                or (other and (other not in ids or other == gold))
                or (kind == "near" and not other)):
            raise ValueError(f"Invalid case {c}")
        seen.add(c["id"])
    return cases


def inspect_case(case, fused):
    # Recover both original rankings from HybridSearch's full union.
    ranks = {m: [r["document"]["id"] for r in sorted(
        (r for r in fused if r[m+"_rank"] is not None),
        key=lambda r: r[m+"_rank"])] for m in METHODS[:2]}
    ranks["rrf"] = [r["document"]["id"] for r in fused]
    a, b = ranks["bm25"], ranks["semantic"]
    gold = case["gold"]
    positions = {m: v.index(gold)+1 if gold in v else None for m, v in ranks.items()}
    return dict(case, rankings=ranks, gold_rank=positions,
                disagreement=(a[0] != b[0]) if a and b else None,
                top_tie=len(fused)>1 and fused[0]["score"] == fused[1]["score"],
                scores=[float(r["score"]) for r in fused])


def summarize(rows):
    valid = [r for r in rows if r["gold"]]
    disagreed = [r for r in valid if r["disagreement"]]
    report = {"total": len(rows), "excluded": len(rows)-len(valid),
              "missing_top": sum(r["disagreement"] is None for r in valid),
              "top_ties": sum(r["top_tie"] for r in valid)}
    for name, group in [("all", valid), ("disagreements", disagreed),
                        ("near", [r for r in valid if r["kind"] == "near"])]:
        stats = report[name] = {"n": len(group)}
        if not group:
            continue
        for m in METHODS:
            pos = [r["gold_rank"][m] for r in group]
            stats[m] = dict(hits=sum(p == 1 for p in pos),
                            recall5=mean(bool(p and p <= 5) for p in pos),
                            mrr10=mean(1/p if p and p <= 10 else 0 for p in pos))
            if m != "rrf":
                delta = [(r["gold_rank"]["rrf"] == 1) - (p == 1)
                         for r, p in zip(group, pos)]
                stats[m].update(rrf_wins=delta.count(1), rrf_losses=delta.count(-1),
                                unchanged=delta.count(0))
    return report


def main():
    from hybrid_search import HybridSearch
    from main import load_documents, DOCUMENTS_PATH
    docs = load_documents(DOCUMENTS_PATH)
    cases = load_cases({d["id"] for d in docs})
    engine = HybridSearch(docs)
    rows = [inspect_case(c, engine.search(c["question"], top_k=10, candidate_k=10))
            for c in cases]
    report = summarize(rows)
    out = ROOT / "evaluation/runs" / datetime.now(timezone.utc).strftime("pilot-%Y%m%dT%H%M%S%fZ")
    out.mkdir(parents=True)
    (out/"details.json").write_text(json.dumps(rows, indent=2), encoding="utf8")
    summary = json.dumps(report, indent=2)
    (out/"summary.json").write_text(summary, encoding="utf8")
    print(summary, out)


if __name__ == "__main__":
    main()
