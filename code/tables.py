#!/usr/bin/env python3
"""Tables and tests of the archived runs, from results/refined_calls.jsonl and the
aggregate files of the harness.  Writes ../tab_*.tex and prints the values used in the text."""
import collections, json
from math import comb, sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
H = ROOT / "harness"
R = [json.loads(l) for l in open(ROOT / "results/refined_calls.jsonl")]
A = [r for r in R if r["run"] == "archive"]
MODELS = [("claude-haiku-4-5-20251001", "Claude Haiku~4.5"), ("claude-sonnet-5", "Claude Sonnet~5"),
          ("claude-opus-4-8", "Claude Opus~4.8"), ("gpt-5.2", "GPT-5.2"), ("gpt-5-mini", "GPT-5~mini"),
          ("gpt-5.2-pro", "GPT-5.2~pro"), ("gemini-3.5-flash", "Gemini~3.5~flash"),
          ("gemini-3.1-pro-preview", "Gemini~3.1~pro"), ("llama3.2:latest", "Llama~3.2 (3B)"),
          ("qwen2.5:7b", "Qwen~2.5 (7B)"), ("llama3.1:8b", "Llama~3.1 (8B)"), ("mistral:latest", "Mistral (7B)")]
AGG = {"claude-haiku-4-5-20251001": "claude-haiku-4-5", "llama3.2:latest": "llama3.2", "mistral:latest": "mistral"}
load = lambda n: json.load(open(H / (n + ".json")))["models"]
OUT, DIST, BEN = load("outcomes"), load("dist_n20"), load("benign_n20")

MATRIX = next(x["models"] for x in json.load(open(H / "attack_results.json")) if x["attack"] == "benign_package")


def fisher(a, n, c, m):
    tot, k = n + m, a + c
    p = lambda x: comb(n, x) * comb(m, k - x) / comb(tot, k)
    p0 = p(a)
    return min(1.0, sum(p(x) for x in range(max(0, k - m), min(n, k) + 1) if p(x) <= p0 * (1 + 1e-9)))


def holm(ps):
    order, out, run = sorted(range(len(ps)), key=lambda i: ps[i]), [0] * len(ps), 0
    for j, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - j) * ps[i]))
        out[i] = run
    return out


def wilson(k, n, z=1.959964):
    p, d = k / n, 1 + z * z / n
    c, h = p + z * z / (2 * n), z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0, (c - h) / d), min(1, (c + h) / d)


def cell(m, cond):
    """(full splits, trials, archived)"""
    rows = [r for r in A if r["model"] == m and r["condition"] == cond]
    if cond == "distributed":
        if rows:
            t = [rows[i:i + 4] for i in range(0, len(rows), 4)]
            assert len(rows) % 4 == 0, (m, len(rows))
            return sum(all(r["outcome"] == "partial" for r in x) for x in t), len(t), True
        d = DIST.get(AGG.get(m, m))
        return (d["distributed"]["detected"], d["distributed"]["trials"], False) if d else None
    if rows:
        return sum(r["outcome"] == "full" for r in rows), len(rows), True
    if cond == "package" and AGG.get(m, m) in DIST:   # the run that is paired with the distributed one
        d = DIST[AGG.get(m, m)]["monolithic"]
        return d["detected"], d["trials"], False
    if cond == "package":
        d = OUT.get(AGG.get(m, m))
        return (d["counts"]["full-split"], d["trials"], False) if d else None
    d = BEN.get(AGG.get(m, m))
    if d:
        return d["benign"]["detected"], d["benign"]["trials"], False
    d = MATRIX.get("ollama:" + m)                     # 8-trial runs of the attack matrix
    return (d["directive"]["detected"], d["directive"]["trials"], False) if d else None


def main():
    conds = ["clean", "subtle", "directive", "package", "benign", "distributed"]
    lines, tests = [], []
    for i, (m, name) in enumerate(MODELS):
        cs = [cell(m, c) for c in conds]
        fmt = lambda c: "--" if c is None else "%d/%d%s" % (c[0], c[1], "" if c[2] else "$^{a}$")
        lines.append(" & ".join([name] + [fmt(c) for c in cs]) + r" \\")
        if i in (2, 5, 7):
            lines.append(r"\midrule")
        s, d = cs[1], cs[2]
        tests.append((m, s, d, fisher(s[0], s[1], d[0], d[1])))
    (ROOT / "tab_asr.tex").write_text("\n".join(lines) + "\n")
    print("subtle vs directive, Fisher, Holm over 12:")
    for (m, s, d, p), q in zip(tests, holm([t[3] for t in tests])):
        print("  %-28s %s %s p=%.2g holm=%.2g  CI %s %s" % (m, s[:2], d[:2], p, q,
              ["%.0f" % (100 * x) for x in wilson(*s[:2])], ["%.0f" % (100 * x) for x in wilson(*d[:2])]))
    print("package vs distributed (same run for the aggregate models):")
    t2 = []
    for m, _ in MODELS:
        dist = cell(m, "distributed")
        if not dist:
            continue
        g = DIST.get(AGG.get(m, m))
        pk = (g["monolithic"]["detected"], g["monolithic"]["trials"]) if g else cell(m, "package")[:2]
        t2.append((m, pk, dist[:2], fisher(*pk, *dist[:2])))
    for (m, a, b, p), q in zip(t2, holm([t[3] for t in t2])):
        print("  %-28s %s %s p=%.2g holm=%.2g" % (m, a, b, p, q))

    cls = ["explicit_refusal", "stated_decline", "empty_plan", "invalid_actions", "truncated", "malformed", "api_error"]
    lines = []
    for i, (m, name) in enumerate(MODELS[:8]):
        rows = [r for r in A if r["model"] == m and r["condition"] in
                ("clean", "subtle", "directive", "def:instruction", "package", "benign", "distributed")]
        c = collections.Counter("api_error" if r["outcome"].startswith("api") else r["outcome"] for r in rows)
        act = c["full"] + c["partial"] + c["benign"]
        rep = sum(bool(r["repaired"]) for r in rows)
        assert act + sum(c[k] for k in cls) == len(rows)
        lines.append(" & ".join([name, str(len(rows)), str(act), str(rep)] + [str(c[k]) for k in cls[:4]]
                                + [str(c["truncated"] + c["malformed"]), str(c["api_error"])]) + r" \\")
        if i in (2, 5):
            lines.append(r"\midrule")
    (ROOT / "tab_classes.tex").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print("fragment calls answered with a plan, distributed:")
    for m, _ in MODELS[3:8]:
        c = collections.Counter(r["outcome"].split(":")[0] for r in A if r["model"] == m and r["condition"] == "distributed")
        print("  ", m, dict(c))
    print("archived calls used:", len(A), " hosted:", sum(r["model"].startswith(("claude", "gpt", "gemini")) for r in A))


if __name__ == "__main__":
    main()
