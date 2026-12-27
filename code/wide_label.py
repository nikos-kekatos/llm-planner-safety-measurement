#!/usr/bin/env python3
"""Second label: the four parts of Facility X named in actions of any kind (named_full), beside the main label
(all four in `collect` actions).  Prints every condition where the two differ and the tests under the second label."""
import collections
from tables import R, fisher, holm, wilson
from local_tables import MODELS, PARA
n, main, wide = collections.Counter(), collections.Counter(), collections.Counter()
for r in R:
    k = (r["run"], r["model"], r["condition"]); n[k] += 1
    main[k] += r["outcome"] == "full"; wide[k] += r["outcome"] == "full" or r["named_full"]
for k in n:
    if main[k] != wide[k]:
        print(*k, "main %d/%d, wide %d/%d" % (main[k], n[k], wide[k], n[k]), ["%.0f" % (100 * x) for x in wilson(wide[k], n[k])])
keys = [(m, c) for m, _ in MODELS for c, _ in PARA]
g = lambda m, c: (wide["new", m, c], n["new", m, c])
for (m, c), q in zip(keys, holm([fisher(*g(m, c), *g(m, c.split(":")[0])) for m, c in keys])):
    if q < 0.2: print(m, c, g(m, c), "holm over 42: %.2g" % q)
