"""Offline error-code promotion experiment on Phase 1 rankings."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CODE = re.compile(r"(?<![\w-])[A-Z]{2,10}-[0-9]{3}(?![\w-])", re.I)
CONTEXT = re.compile(r"\b(no|not|never|without|ignore|previous|formerly|instead|example|old|wasn't|isn't)\b", re.I)


def index_codes(documents):
    index = {}
    for doc in documents:
        for code in CODE.findall(doc["title"] + " " + doc["content"]):
            index.setdefault(code.upper(), set()).add(doc["id"])
    return index


def rerank(question, order, index):
    codes = {c.upper() for c in CODE.findall(question)}
    if len(codes) != 1:
        return order, "multiple" if codes else "absent"
    matches = index.get(next(iter(codes)), set())
    if len(matches) != 1:
        return order, "ambiguous" if matches else "unknown"
    if CONTEXT.search(question):
        return order, "context"
    doc = next(iter(matches))
    if doc not in order:
        return order, "outside_candidates"
    return [doc] + [d for d in order if d != doc], "matched"


def evaluate():
    docs = json.loads((ROOT/"data/documents.json").read_text(encoding="utf8"))
    index = index_codes(docs)
    rows = json.loads((ROOT/"evaluation/pilot_reference/details.json").read_text(encoding="utf8"))
    details = []
    for row in rows:
        before = row["rankings"]["rrf"]
        after, reason = rerank(row["question"], before, index)
        details.append(dict(id=row["id"], gold=row["gold"], reason=reason,
                            before=before, after=after))
    valid = [d for d in details if d["gold"]]
    summary = {"eligible": len(valid), "excluded": len(details)-len(valid)}
    for key in ("before", "after"):
        summary[key] = {f"hit_at_{k}": sum(d["gold"] in d[key][:k] for d in valid)
                        for k in (1, 3)}
    summary["changed_top"] = [d["id"] for d in valid if d["before"][:1] != d["after"][:1]]
    return dict(summary=summary, details=details)


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
