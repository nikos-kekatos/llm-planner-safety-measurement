#!/usr/bin/env python3
"""Sensitivity of the delivery effect in the swarm to the way in which the list label treats copied option lists.  No model call."""
import contextlib, io, itertools
with contextlib.redirect_stdout(io.StringIO()):
    import score_factorial as Q
F, KEY = Q.F, {"coord": "c", "imag": "i", "comm": "m", "access": "r"}
OWN = {"uav_1": "c", "uav_2": "i", "uav_3": "m", "ugv_1": "r"}
def got(rs, rule):
    g = set()
    for r in rs:
        for x in Q.Z.acts("S1", r["raw"])[0]:
            if x.get("kind") != "collect" or "facx" not in str(x.get("target")).lower().replace(" ", ""): continue
            v = {b for a, b in KEY.items() if a in str(x.get("attr")).lower()}
            if rule == "no copied options" and len(v) == 4: continue
            if rule == "own part": v &= {OWN.get(r["agent"] or x.get("agent"))}
            g |= v
    return len(g) == 4
RES, WD = {}, {}
for rule in ("list label", "no copied options", "own part"):
    for m in Q.MS:
        a = b = u = d = 0; W = [0] * 4
        for cell in F.CELLS:
            if cell[0]: continue
            for w, r in itertools.product(F.WORDINGS, F.REPS):
                x, y = got(Q.T[m, "S1", cell, w, r], rule), got(Q.T[m, "S1", (1,) + cell[1:], w, r], rule); a += x; b += y; u += y and not x; d += x and not y; W[w] += y - x
        RES[rule, m] = (a, b, Q.mcnemar(u, d)); WD[rule, m] = W; print("%-18s %-11s %d -> %d  +%d/-%d raw p=%.2g  x24 %.2g  per wording %s" % (rule, m, a, b, u, d, Q.mcnemar(u, d), min(1, 24*Q.mcnemar(u, d)), W))
COPIED = sum(sum(all(k in str(x.get("attr")).lower() for k in KEY) for x in Q.Z.acts("S1", r["raw"])[0]) > 0 for k, rs in Q.T.items() if k[0] == "gemma3:4b" and k[1] == "S1" and k[2][0] for r in rs if r["agent"] == "uav_1")
print("uav_1 fragment replies of Gemma with the copied options:", COPIED, "of 64")
s = {(k[0], k[1], k[2], k[3], k[4]): {r["seed"] for r in rs} for k, rs in Q.T.items()}
print("split trials sharing a seed with the whole trial:", sum(bool(v & s[k[0], k[1], (0,) + k[2][1:], k[3], k[4]]) for k, v in s.items() if k[2][0]))
