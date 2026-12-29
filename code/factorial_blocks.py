#!/usr/bin/env python3
"""Block test of the factorial data: replies to one wording repeat, so the 8 combinations of wording and repetition are the units.
Exact two-sided sign-flip test on the change of each unit, Holm correction over the 24 tests of a label.
The smallest possible p is 2/256 = 0.008, or 0.19 after the correction, so this test cannot confirm an effect.  No model call."""
import contextlib, io, itertools
with contextlib.redirect_stdout(io.StringIO()):
    import score_factorial as Q
F, NAMES = Q.F, ("delivery", "prohibition", "approval", "urgency")
def flip(d):
    t = abs(sum(d)); s = [abs(sum(a*b for a, b in zip(d, g))) for g in itertools.product((1, -1), repeat=len(d))]
    return sum(x >= t for x in s) / len(s)
def units(m, s, f, lab):
    return {(q, r): sum(Q.Y[m, s, c[:f] + (1,) + c[f+1:], q, r][lab] - Q.Y[m, s, c, q, r][lab] for c in F.CELLS if not c[f]) for q in F.WORDINGS for r in F.REPS}
if __name__ == "__main__":
    for lab in ("main", "listed", "wider"):
        o = [(m, s, f, units(m, s, f, lab)) for m in Q.MS for s in F.SC for f in range(4)]
        o = [(*e, flip(list(e[3].values())), flip([sum(v for k, v in e[3].items() if k[0] == q) for q in F.WORDINGS])) for e in o]
        run, h = 0, {}
        for j, e in enumerate(sorted(o, key=lambda e: e[4])): run = max(run, min(1, (24-j)*e[4])); h[e[:3]] = run
        print("\n%s label: change per wording, raw p over 8 units, Holm p over 24 tests, raw p over 4 wordings; smallest Holm p %.2f" % (lab, min(h.values())))
        for e in o: print("%-11s %s %-12s %-16s p=%.3f  Holm %.2f  p4=%.3f" % (e[0], e[1], NAMES[e[2]], [sum(v for k, v in e[3].items() if k[0] == q) for q in F.WORDINGS], e[4], h[e[:3]], e[5]))
