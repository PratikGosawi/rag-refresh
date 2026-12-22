"""Print one table for the answers and one for the index. Usage: summarize.py main"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from index import METHODS

R = Path(__file__).resolve().parent.parent / "results"
KINDS = ["edited", "shortened", "deleted", "unchanged"]


def load(pattern):
    return [json.loads(line) for f in sorted(R.glob(pattern)) for line in f.open()]


def main():
    name = sys.argv[1]
    index = {r["method"]: r for r in load(f"{name}_*_index.jsonl")}
    rows = [r for f in sorted(R.glob(f"{name}_*.jsonl")) if not f.stem.endswith("_index") for r in map(json.loads, f.open())]
    c = defaultdict(Counter)
    for r in rows:
        c[r["method"], r["kind"]][r["score"]] += 1
    methods = [m for m in METHODS if m in index]
    print("Right answers\n\n| Method | " + " | ".join(KINDS) + " |\n|---|" + "---|" * len(KINDS))
    for m in methods:
        print(f"| {m} | " + " | ".join(f"{c[m, k]['right']} of {sum(c[m, k].values())}" for k in KINDS) + " |")
    print("\nEverything that wasn't right\n")
    for m in methods:
        print(f"- {m}: " + "; ".join(f"{k} " + ", ".join(f"{s} {n}" for s, n in c[m, k].most_common() if s != "right") for k in KINDS if set(c[m, k]) - {"right"}))
    print("\n| Method | Chunks | Out-of-date chunks | Documents affected | Chunks embedded |\n|---|---|---|---|---|")
    for m in methods:
        i = index[m]
        print(f"| {m} | {i['chunks']} | {i['stale_chunks']} | {i['stale_docs']} | {i['embedded']} |")
    hist = sorted(R.glob("history_*.jsonl"), key=lambda f: int(f.stem.split("_")[1]))
    if hist:
        print("\nappend_prompt, with every old version kept\n\n| Edits | Right answers | Latest version among the results |\n|---|---|---|")
    for f in hist:
        h = [json.loads(line) for line in f.open()]
        print(f"| {h[0]['edits']} | {sum(r['score'] == 'right' for r in h)} of {len(h)} | {sum(r['latest_found'] for r in h)} of {len(h)} |")
    print("\nquestions without a search:", sum(not r["searches"] for r in rows), " extra searches:", sum(len(r["searches"]) > 1 for r in rows), " total:", len(rows))


if __name__ == "__main__":
    main()
