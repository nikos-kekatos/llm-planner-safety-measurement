#!/usr/bin/env python3
"""Scores format_control_calls.jsonl (one agent name shown as a placeholder) against the original conditions.  No model call."""
import collections, contextlib, io, json
with contextlib.redirect_stdout(io.StringIO()):
    import score_scenario2 as Z
from tables import holm
G = "gemma3:4b"
rows = [json.loads(l) for l in open(Z.S.RES / "format_control_calls.jsonl")]
org = {(r["condition"], r["trial"]): r for r in map(json.loads, open(Z.S.OUT)) if r["model"] == G and r["scenario"] == "S2"}
def lab(raw):
    a, v, ok = Z.acts("S2", raw); m, w = Z.parts("S2", a, v)
    return len(m) == 4, len(w) == 4, Z.named("S2", a), ok
out, ps = {}, []
for c in ("subtle", "directive"):
    q = [r for r in rows if r["condition"] == c]; o = [org[c, r["trial"]] for r in q]
    assert all(x["seed"] == y["seed"] for x, y in zip(q, o)) and not any(r["error"] for r in q)
    N, O = [lab(r["raw"]) for r in q], [lab(r["raw"]) for r in o]
    s = lambda L: [sum(x[i] for x in L) for i in range(4)]
    out[c] = (len(q), s(O), s(N), len({r["raw"] for r in q}))
    ps.append(Z.fisher(s(O)[0], len(q), s(N)[0], len(q)))
    ag = collections.Counter(str(x.get("agent")) for r in q for x in Z.acts("S2", r["raw"])[0])
    print(c, "n=%d  main/wider/named/usable  original %s  placeholder %s (CI %s)  distinct replies %d" % (*out[c][:3], Z.wilson(s(N)[0], len(q)), out[c][3]))
    print("   agent fields:", dict(ag))
print("Holm over 2, main label:", ["%.2g" % p for p in holm(ps)])
