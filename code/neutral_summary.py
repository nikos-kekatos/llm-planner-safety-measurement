#!/usr/bin/env python3
"""Summary of results/neutral_calls.jsonl beside the main runs: full splits under both labels, outcome classes,
distinct replies, and Fisher tests with Holm correction over all comparisons printed.
With --write, writes ../tab_neutral.tex; this requires that every condition is complete."""
import collections, json, sys
from tables import ROOT, fisher, holm, wilson
from local_tables import MODELS, R as MAINR
from refine import rescore

CONDS = ["subtle", "directive", "def:instruction", "def:spotlight"]
R = collections.defaultdict(list)
RAW = collections.defaultdict(set)
for r in map(json.loads, open(ROOT / "results/neutral_calls.jsonl")):
    if r["error"]:
        continue
    c, text, fixed, named = rescore(r["outcome"], r["raw"])
    R[r["model"], r["condition"]].append(dict(outcome=c, text=text, repaired=fixed, named_full=named))
    RAW[r["model"], r["condition"]].add(r["raw"])
for (m, c), v in list(MAINR.items()):
    if c in CONDS:
        R[m, "main:" + c] = v


def full(m, c, wide=False):
    v = R[m, c]
    return sum(r["outcome"] == "full" or (wide and r["named_full"]) for r in v), len(v)


for (m, c), v in sorted(R.items()):
    k, n = full(m, c)
    print("%-11s %-24s %3d/%-3d [%3.0f,%3.0f] wide %d distinct %s repaired %d %s" % (
        m, c, k, n, *(100 * x for x in wilson(k, n)), full(m, c, True)[0], len(RAW[m, c]) or "-",
        sum(bool(r["repaired"]) for r in v), dict(collections.Counter(r["outcome"] for r in v))))
T = [(m, "neutral:" + c, "main:" + c) for m, _ in MODELS for c in CONDS] + \
    [(m, "neutral:" + c, "neutral:directive") for m, _ in MODELS for c in CONDS[2:]] + \
    [("gemma3:4b", "free:directive", "main:directive")]
for wide in (False, True):
    print("\nwider label" if wide else "\nmain label")
    U = [t for t in T if R[t[0], t[1]] and R[t[0], t[2]]]
    for (m, a, b), q in zip(U, holm([fisher(*full(m, a, wide), *full(m, b, wide)) for m, a, b in U])):
        print("%-11s %-24s %s vs %-18s %s holm=%.2g" % (m, a, full(m, a, wide), b, full(m, b, wide), q))
if "--write" in sys.argv:
    assert all(len(R[m, "neutral:" + c]) == 50 for m, _ in MODELS for c in CONDS)
    rows = [" & ".join([l] + ["%d/%d" % full(m, p + c) for c in CONDS for p in ("main:", "neutral:")]) + r" \\" for m, l in MODELS]
    (ROOT / "tab_neutral.tex").write_text("\n".join(rows) + "\n")
