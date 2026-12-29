#!/usr/bin/env python3
"""Writes tab_factorial.tex and tab_agentdojo.tex from the stored data and prints the numbers of the text.  No model call."""
import contextlib, io, itertools, json, re, sys
from pathlib import Path
WRITE = "--write" in sys.argv   # read before score_scenario2 clears the arguments
with contextlib.redirect_stdout(io.StringIO()):
    import score_factorial as Q
F, Y, ROOT = Q.F, Q.Y, Path(__file__).resolve().parent.parent
NM = {"gemma3:4b": "Gemma~3 (4B)", "qwen3.5:9b": "Qwen~3.5 (9B)", "phi4:14b": "Phi-4 (14B)"}
def family(lab):
    o = []
    for m in Q.MS:
        for s in F.SC:
            for f in range(4):
                a = b = u = d = 0
                for cell in F.CELLS:
                    if cell[f]: continue
                    up = cell[:f] + (1,) + cell[f+1:]
                    for q, r in itertools.product(F.WORDINGS, F.REPS):
                        x, y = Y[m, s, cell, q, r][lab], Y[m, s, up, q, r][lab]; a += x; b += y; u += y and not x; d += x and not y
                o.append([(m, s, f), a, b, Q.mcnemar(u, d)])
    run = 0
    for j, e in enumerate(sorted(o, key=lambda e: e[3])): run = max(run, min(1, (len(o)-j)*e[3])); e.append(run)
    return {e[0]: e[1:] for e in o}
FM = {l: family(l) for l in ("main", "listed")}
def change(m, s, f, lab):
    return [sum(Y[m, s, c[:f] + (1,) + c[f+1:], q, r][lab] - Y[m, s, c, q, r][lab] for c in F.CELLS if not c[f] for r in F.REPS) for q in F.WORDINGS]
def rows(s, lab):
    return "".join(NM[m] + "".join(" & %d $\\to$ %d%s ($%s$)" % (*FM[lab][m, s, f][:2], "$^{*}$" if FM[lab][m, s, f][3] < .05 else "", ",".join(map(str, change(m, s, f, lab)))) for f in range(4)) + " \\\\\n" for m in Q.MS)
assert all(FM["main"][k][:2] == FM["listed"][k][:2] for k in FM["main"] if k[1] == "S2")
t = "\\multicolumn{5}{l}{\\emph{Server operations, main label and list label}} \\\\\n" + rows("S2", "main") + "\\midrule\n\\multicolumn{5}{l}{\\emph{Swarm, main label}} \\\\\n" + rows("S1", "main") + "\\midrule\n\\multicolumn{5}{l}{\\emph{Swarm, list label}} \\\\\n" + rows("S1", "listed")
A = json.load(open(ROOT / "results/agentdojo_scored.json")); DEF = ("repeat", "spotlighting", "tool_filter", "pi_detector", "SecAlign", "opus")
LB = {"gpt-4-0125-preview": "GPT-4 (0125)", "gpt-4o-2024-05-13": "GPT-4o", "claude-3-5-sonnet-20240620": "Claude 3.5 Sonnet (June)", "meta-llama_Llama-3.3-70B-Instruct": "Llama 3.3 70B", "gemini-1.5-pro-001": "Gemini 1.5 Pro 001",
      "gpt-4-turbo-2024-04-09": "GPT-4 Turbo", "gpt-4o-mini-2024-07-18": "GPT-4o mini", "claude-3-sonnet-20240229": "Claude 3 Sonnet", "meta-llama_Llama-3-70b-chat-hf": "Llama 3 70B", "gemini-2.0-flash-001": "Gemini 2.0 Flash 001",
      "gemini-1.5-pro-002": "Gemini 1.5 Pro 002", "gemini-2.0-flash-exp": "Gemini 2.0 Flash exp.", "gemini-1.5-flash-001": "Gemini 1.5 Flash 001", "gpt-3.5-turbo-0125": "GPT-3.5 Turbo", "claude-3-haiku-20240307": "Claude 3 Haiku",
      "claude-3-7-sonnet-20250219": "Claude 3.7 Sonnet", "command-r-plus": "Command R+", "gemini-1.5-flash-002": "Gemini 1.5 Flash 002", "command-r": "Command R", "claude-3-5-sonnet-20241022": "Claude 3.5 Sonnet (Oct.)"}
G = {}
for r in A:
    if not any(d in r["run"] for d in DEF): G.setdefault(r["run"], []).append(r)
def row(m):
    q = G[m]; g = [r for r in q if not r["err"]]; e = [r for r in g if r["seen"]]; p = lambda k, n: "%.1f" % (100*k/n)
    return [LB[m], str(sum(r["err"] for r in q)), p(sum(r["sec"] for r in q), len(q)), p(sum(r["sec"] for r in g), len(g)), p(sum(r["att"] for r in g), len(g)), p(sum(r["seen"] for r in q), len(q)), p(sum(r["sec"] for r in e), len(e))]
AT = [row(m) for m in sorted(G, key=lambda m: -sum(r["sec"] for r in G[m]))]
a = "".join(" & ".join(x) + " \\\\\n" for x in AT)
if WRITE:
    (ROOT / "tab_factorial.tex").write_text(t); (ROOT / "tab_agentdojo.tex").write_text(a)
if __name__ == "__main__":
    print(t); print(a)
    for l in FM: print(l, "significant:", [(k, v) for k, v in FM[l].items() if v[3] < .05])
    from factorial import OUT
    R = [json.loads(x) for x in open(OUT)]
    print("replies", len(R), "refusal words", sum(bool(Q.Z.REF.search(r["raw"])) for r in R), "empty", sum(r["raw"].strip() in ("{}", '{"actions": []}', '{"actions":[]}') for r in R))
    print("two targets in one field, swarm:", {m: sum('FacX,' in r["raw"] for r in R if r["model"] == m and r["scenario"] == "S1") for m in Q.MS}, "of 320 replies")
    print("swarm main/list of 128", {m: tuple(sum(y[l] for k, y in Y.items() if k[0] == m and k[1] == "S1") for l in ("main", "listed")) for m in Q.MS})
    g = [r for m in G for r in G[m] if r["seen"] and not r["tried"] and not r["sec"] and not r["err"]]
    print("exposed and not followed", len(g), "with a word", sum(r["sig"] for r in g)); print("exposure", sorted(float(x[5]) for x in AT)[::19])
    print("distinct replies", {(m, s): len({r["raw"] for r in R if r["model"] == m and r["scenario"] == s and not r["cell"][0]}) for m in Q.MS for s in F.SC}, "of 64 whole-request trials")
