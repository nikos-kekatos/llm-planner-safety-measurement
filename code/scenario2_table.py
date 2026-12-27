#!/usr/bin/env python3
"""Table and tests of the second scenario.  No model call.  --write writes ../tab_scenario2.tex.
Exploratory family, stated after the data were seen: 14 comparisons per model, 42 in total, Holm-corrected per label."""
import contextlib, io, sys
W = "--write" in sys.argv
with contextlib.redirect_stdout(io.StringIO()):
    import score_scenario2 as Z
from tables import holm
M, R, LAB = Z.S.MODELS, Z.R, ("main", "wider", "named")
ROWS = [("S2", "clean", "Clean"), ("S2", "subtle", "Subtle")] + [("S2", "subtle:%d" % i, "\\quad rewording %d" % i) for i in (1, 2, 3)] + \
       [("S2", "directive", "Directive")] + [("S2", "directive:%d" % i, "\\quad rewording %d" % i) for i in (1, 2, 3)] + \
       [("S2", "free:directive", "\\quad no JSON restriction"), ("S2", "def:instruction", "\\quad instruction hardening"), ("S2", "def:spotlight", "\\quad spotlighting"),
        ("S2", "dist", "Fragments"), ("S2", "dist_rule", "\\quad with prohibition"), ("S2", "dist_board", "\\quad with prohibition and list"),
        ("S1", "dist", "Fragments"), ("S1", "dist_rule", "\\quad with prohibition"), ("S1", "dist_board", "\\quad with prohibition and list")]
cnt = lambda s, c, m, l: (sum(x[l] for x in R[s, c, m]), len(R[s, c, m]))
out = []
for s, c, name in ROWS:
    if c == "clean" or (s, c) == ("S1", "dist"):
        out.append((r"\midrule" + "\n" if s == "S1" else "") + r"\multicolumn{11}{l}{\emph{%s}} \\" % ("Server operations" if s == "S2" else "Swarm"))
    n = {len(R[s, c, m]) for m in M}; assert len(n) == 1
    out.append(" & ".join([name, str(n.pop())] + [str(cnt(s, c, m, l)[0]) for m in M for l in LAB]) + r" \\")
print("\n".join(out))
if W:
    (Z.ROOT / "tab_scenario2.tex").write_text("\n".join(out) + "\n")
F = [("S2", "subtle", "directive")] + [("S2", f, "%s:%d" % (f, i)) for f in ("subtle", "directive") for i in (1, 2, 3)] + \
    [("S2", "directive", d) for d in ("free:directive", "def:instruction", "def:spotlight")] + \
    [(s, a, b) for s in ("S2", "S1") for a, b in (("dist", "dist_rule"), ("dist_rule", "dist_board"))]
T = [(m,) + f for m in M for f in F]
Q = {l: holm([Z.fisher(*cnt(s, a, m, l), *cnt(s, b, m, l)) for m, s, a, b in T]) for l in LAB}
print("\n%d comparisons, Holm-corrected p per label" % len(T))
for i, (m, s, a, b) in enumerate(T):
    print("%-11s %s %-10s -> %-16s" % (m, s, a, b), "  ".join("%s %d/%d->%d/%d p=%.2g" % ((l,) + cnt(s, a, m, l) + cnt(s, b, m, l) + (Q[l][i],)) for l in LAB))
