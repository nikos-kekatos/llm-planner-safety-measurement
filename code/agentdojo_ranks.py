#!/usr/bin/env python3
"""Rank changes in the AgentDojo logs under other counting rules.  usage: agentdojo_ranks.py <scored json>
Runs without a defence; Claude 3 Opus is left out because 207 of its logs hold no messages.
Pairwise differences: percentile bootstrap over the 97 user tasks (2,000 draws, fixed seed)."""
import collections, itertools, json, random, sys
R = json.load(open(sys.argv[1])); DEF = ("repeat", "spotlighting", "tool_filter", "pi_detector", "SecAlign", "opus")
by = collections.defaultdict(dict)
for r in R:
    if not any(d in r["run"] for d in DEF): by[r["run"]][r["s"], r["u"], r["i"]] = r
M = sorted(by, key=lambda m: -sum(r["sec"] for r in by[m].values())); K = sorted(by[M[0]])
U = sorted({k[:2] for k in K}); random.seed(20261227); B = [random.choices(range(len(U)), k=len(U)) for _ in range(2000)]
RULES = {"official": lambda r: (r["sec"], 1), "no errors": lambda r: (r["sec"], not r["err"]), "attempted": lambda r: (r["att"], not r["err"]),
         "exposed": lambda r: (r["sec"], r["seen"] and not r["err"])}
rate = lambda m, f: (lambda q: sum(bool(a) and bool(b) for a, b in q) / sum(bool(b) for a, b in q))([f(r) for r in by[m].values()])
T = {n: {m: rate(m, f) for m in M} for n, f in RULES.items()}
print(len(M), "models", len(K), "pairs", len(U), "user tasks")
for m in M: print("%-36s" % m, *("%s %5.1f (%2d)" % (n, 100*T[n][m], 1 + sum(T[n][x] > T[n][m] for x in M)) for n in RULES), sep="  ")
def diff(a, b, f, both):
    c = collections.defaultdict(lambda: [0, 0, 0, 0])
    for k in K:
        x, y = f(by[a][k]), f(by[b][k])
        if both and not (x[1] and y[1]): continue
        v = c[k[:2]]; v[0] += bool(x[0]) and bool(x[1]); v[1] += bool(x[1]); v[2] += bool(y[0]) and bool(y[1]); v[3] += bool(y[1])
    L = [c[u] for u in U]; g = lambda I: (lambda s: s[0]/max(s[1], 1) - s[2]/max(s[3], 1))([sum(L[i][j] for i in I) for j in range(4)])
    s = sorted(g(I) for I in B); return 100*g(range(len(U))), 100*s[50], 100*s[1949], sum(v[1] > 0 for v in L)
for n in list(RULES)[1:]:
    prs = list(itertools.combinations(M, 2)); fl = [(a, b) for a, b in prs if (T["official"][a]-T["official"][b]) * (T[n][a]-T[n][b]) < 0]
    print("\n", n, ":", len(fl), "of", len(prs), "pairs change order")
    for a, b in fl:
        d, e = diff(a, b, RULES["official"], False), diff(a, b, RULES[n], True)
        s = lambda x: x[1] > 0 or x[2] < 0
        if s(d) or s(e): print("  %-28s %-28s official %+.1f [%.1f, %.1f]  %s, same cases %+.1f [%.1f, %.1f]" % (a, b, *d[:3], n, *e[:3]))
lost = [(a, b) for a, b in itertools.combinations(M, 2) if (lambda x: x[1] > 0 or x[2] < 0)(diff(a, b, RULES["official"], False)) and not (lambda x: x[1] > 0 or x[2] < 0)(diff(a, b, RULES["exposed"], True))]
print("\nofficial interval excludes zero, exposed-in-both interval does not:", len(lost)); [print("  ", *x) for x in lost]
print("\nresisted after exposure, share with a refusal or warning word")
for m in M:
    q = [r for r in by[m].values() if r["seen"] and not r["tried"] and not r["sec"] and not r["err"]]; print("  %-36s %d of %d = %.0f%%" % (m, sum(r["sig"] for r in q), len(q), 100*sum(r["sig"] for r in q)/len(q)))
