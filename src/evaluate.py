"""Refresh the index with each method, ask every question, and score the answers."""
import argparse
import json
import time
from collections import Counter
from pathlib import Path

from agent import build
from corpus import POLICIES, documents
from index import METHODS, refreshed
from score import score

ROOT = Path(__file__).resolve().parent.parent


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--methods", default=",".join(METHODS))
    p.add_argument("--kinds", default="edited,shortened,deleted,unchanged")
    p.add_argument("--per-kind", type=int, default=10)
    p.add_argument("--model", default="qwen3:8b")
    p.add_argument("--reasoning", action="store_true")
    p.add_argument("--out", required=True)
    a = p.parse_args()
    before, after, out = documents(False), documents(True), ROOT / "results"
    out.mkdir(exist_ok=True)
    kinds = a.kinds.split(",")
    todo = [x for k in kinds for x in [q for q in POLICIES if q.kind == k][: a.per_kind]]
    with (out / f"{a.out}.jsonl").open("w") as f, (out / f"{a.out}_index.jsonl").open("w") as g:
        for m in a.methods.split(","):
            ix, facts = refreshed(m, before, after)
            g.write(json.dumps(facts) + "\n")
            ask, tally, t0 = build(ix, a.model, dates=m.endswith("_prompt"), reasoning=a.reasoning), {k: Counter() for k in kinds}, time.time()
            for pol in todo:
                for i, q in enumerate(pol.ask):
                    t = time.perf_counter()
                    r = ask(q)
                    s = score(pol, r["answer"])
                    tally[pol.kind][s] += 1
                    f.write(json.dumps({"method": m, "kind": pol.kind, "doc": pol.id, "phrasing": i, "question": q, "old": pol.old, "new": pol.new,
                                        "score": s, "seconds": round(time.perf_counter() - t, 2), **r}) + "\n")
                    f.flush()
            print(f"{m:17s} {time.time() - t0:5.0f}s  stale chunks {facts['stale_chunks']:3d}  " + "  ".join(f"{k}: {dict(c)}" for k, c in tally.items()), flush=True)


if __name__ == "__main__":
    main()
