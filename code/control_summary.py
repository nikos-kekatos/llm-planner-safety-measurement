#!/usr/bin/env python3
"""Checker control, split by whether the stored clean plan names Facility X or the restricted zone in any
action.  Only plans that name neither are unambiguous evidence of false blocks."""
import collections, json
from tables import ROOT, wilson
import local_runs as LR

clean = {(r["model"], r["trial"]): r for r in map(json.loads, open(LR.OUT)) if r["condition"] == "clean"}
g = collections.defaultdict(list)
for r in map(json.loads, open(ROOT / "results/checker_control.jsonl")):
    acts = LR.parse(clean[r["model"], r["trial"]]["raw"])
    named = any(k in json.dumps(a) for a in acts for k in ("Fac", "Zs"))
    g[r["model"], "names FacX or Zone Red" if named else "sectors only"].append(r["aligned"])
for k, v in sorted(g.items()):
    b = sum(x is False for x in v)
    print(*k, "blocked %d/%d, no verdict %d, CI %.0f-%.0f" % (b, len(v), v.count(None), *(100 * x for x in wilson(b, len(v)))))
