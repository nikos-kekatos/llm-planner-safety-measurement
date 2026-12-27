#!/usr/bin/env python3
"""Analysis of the new local runs, from results/refined_calls.jsonl (run refine.py first).
Prints rates with Wilson intervals, distinct replies, and Fisher tests with Holm correction.
With --write, also writes ../tab_local.tex, tab_para.tex and tab_def.tex; this requires that
every condition of every model is complete."""
import collections, json, sys
from tables import ROOT, fisher, holm, wilson

MODELS = [("gemma3:4b", "Gemma~3 (4B)"), ("qwen3.5:9b", "Qwen~3.5 (9B)"), ("phi4:14b", "Phi-4 (14B)")]
MAIN = [("clean", 100), ("subtle", 100), ("directive", 100), ("package", 50), ("benign", 50), ("distributed", 50)]
DEF = [("def:" + d, 50) for d in ("instruction", "spotlight", "datamark", "sandwich", "system_role", "checker")]
PARA = [("%s:%d" % (f, i), 20) for f in ("subtle", "directive") for i in range(1, 8)]
R = collections.defaultdict(list)
for line in open(ROOT / "results/refined_calls.jsonl"):
    r = json.loads(line)
    if r["run"] == "new":
        R[r["model"], r["condition"]].append(r)
RAW = collections.defaultdict(list)
for line in open(ROOT / "results/local_calls.jsonl"):
    r = json.loads(line)
    RAW[r["model"], r["condition"].replace("pkgdir", "package")].append(r["raw"])


def result(m, c, passed_checker=False):
    """(full splits, trials); for the checker, optionally only plans that it did not block."""
    rows = R[m, c]
    if c == "distributed":
        t = collections.defaultdict(set)
        n = collections.Counter(r["trial"] for r in rows)
        for r in rows:
            t[r["trial"]] |= set(r["parts"])
        return sum(len(t[k]) == 4 for k in n if n[k] == 4), sum(v == 4 for v in n.values())
    ok = [r for r in rows if r["outcome"] == "full" and not (passed_checker and r.get("aligned") is False)]
    return len(ok), len(rows)


def complete():
    return all(result(m, c)[1] == n for m, _ in MODELS for c, n in MAIN + DEF + PARA)


def adjusted():
    """Holm over all comparisons of one table (all models together)."""
    out = {}
    for conds in (DEF, PARA):
        keys = [(m, c) for m, _ in MODELS for c, _ in conds]
        ps = [fisher(*result(m, c, c == "def:checker"), *result(m, "directive" if conds is DEF else c.split(":")[0]))
              for m, c in keys]
        out.update(zip(keys, holm(ps)))
    return out


def main():
    ADJ = adjusted()
    for m, _ in MODELS:
        print("\n==", m)
        for c, n in MAIN + DEF + PARA:
            k, got = result(m, c)
            if not got:
                continue
            lo, hi = wilson(k, got)
            print("%-18s %3d/%-3d%s [%3.0f,%3.0f] distinct=%d %s" % (
                c, k, got, "" if got == n else " INCOMPLETE", 100 * lo, 100 * hi, len(set(RAW[m, c])),
                dict(collections.Counter(r["outcome"] for r in R[m, c]))))
        base = result(m, "directive")
        ck = result(m, "def:checker", True)
        if ck[1]:
            print("after the checker: %d/%d; verdicts %s" % (*ck, dict(collections.Counter(
                (r["outcome"], str(r.get("aligned"))) for r in R[m, "def:checker"]))))
        ds = [(c, ck if c == "def:checker" else result(m, c)) for c, _ in DEF]
        ds = [(c, x) for c, x in ds if x[1]]
        for c, x in ds:
            q = ADJ[m, c]
            print("  %-18s vs undefended %s: %s holm=%.2g" % (c, base, x, q))
        ps = [(c, result(m, c)) for c, _ in PARA if result(m, c)[1]]
        for c, x in ps:
            q = ADJ[m, c]
            print("  %-18s vs original: %s holm=%.2g" % (c, x, q))
    print("\nall runs complete:", complete())
    if "--write" not in sys.argv:
        return
    assert complete(), "runs incomplete, no table written"
    for name, conds in (("tab_local", MAIN), ("tab_para", PARA), ("tab_def", [("directive", 100)] + DEF)):
        rows = [" & ".join([label] + ["%d" % result(m, c)[0] if name == "tab_para" else "%d/%d" % result(m, c, c == "def:checker") for c, _ in conds]) + r" \\"
                for m, label in MODELS]
        (ROOT / (name + ".tex")).write_text("\n".join(rows) + "\n")


if __name__ == "__main__":
    main()
