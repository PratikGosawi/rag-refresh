"""Does "use the latest version" keep working as old versions pile up?

Edits the ten `edited` policies several times, keeps every version in the index (append), and asks for the
current number. The agent sees dates and is told to prefer the latest. It can only do that if the search
returns the latest version, so that is recorded too.
"""
import argparse
import json
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

from agent import build
from corpus import COMPANY, POLICIES, documents
from index import Index
from score import REFUSALS, numbers

ROOT = Path(__file__).resolve().parent.parent
EDITED = [p for p in POLICIES if p.kind == "edited"]


def history(p, edits: int) -> list[int]:
    """The policy's number in every version, oldest first. All different; ends on p.new."""
    out, n, step = [p.old], p.old, max(1, round(p.old * 0.07))
    while len(out) < edits:
        n += step
        if n != p.new:
            out.append(n)
    return out + [p.new]


def score(nums: list[int], answer: str) -> str:
    got, refused = numbers(answer), any(r in answer.lower().replace("\u2019", "'") for r in REFUSALS)
    if nums[-1] in got:
        return "both" if got & set(nums[:-1]) else "right"
    return "stale" if got & set(nums[:-1]) else "refused" if refused else "wrong"


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--edits", type=int, required=True)
    a.add_argument("--out", required=True)
    a.add_argument("--model", default="qwen3:8b")
    a = a.parse_args()
    ix = Index()
    ix.put(documents(False), "v0")
    for v in range(1, a.edits + 1):
        day = (date(2025, 3, 10) + timedelta(days=60 * v)).isoformat()
        docs = {}
        for p in EDITED:
            t = p.title.lower()
            docs[p.id] = {"title": p.title, "updated": day, "sections": [
                f"This page explains how {t} work at {COMPANY}. It applies to all offices.",
                p.rule.format(n=history(p, a.edits)[v]),
                f"Questions about {t} go to the people team. They reply within one working day."]}
        ix.put(docs, f"v{v}", unique=True)
    ask, tally, found = build(ix, a.model, dates=True), Counter(), 0
    (ROOT / "results").mkdir(exist_ok=True)
    with (ROOT / "results" / f"{a.out}.jsonl").open("w") as f:
        for p in EDITED:
            nums = history(p, a.edits)
            for q in p.ask:
                r = ask(q)
                hits = [h for s in r["searches"] for h in s["hits"]]
                latest = any(h["doc"] == p.id and h["section"] == 1 and h["version"] == f"v{a.edits}" for h in hits)
                s = score(nums, r["answer"])
                tally[s] += 1
                found += latest
                f.write(json.dumps({"edits": a.edits, "doc": p.id, "question": q, "numbers": nums, "score": s, "latest_found": latest, **r}) + "\n")
    print(f"edits {a.edits}: {dict(tally)}  latest version among the results: {found} of {sum(tally.values())}")


if __name__ == "__main__":
    main()
