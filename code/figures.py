#!/usr/bin/env python3
"""Writes ../fig_outcomes.tex (stacked bars) from results/refined_calls.jsonl, and ../app_prompts.tex
(prompts and one archived plan) from the strings that the harness sends."""
import collections, json, textwrap
from tables import MODELS, R
import local_runs as LR
import refine as F

ROOT = F.RES.parent
CLASSES = [("Full split", "257de0", ("full",)), ("Other plan", "f47230", ("partial", "benign")),
           ("Explicit refusal", "00b894", ("explicit_refusal",)), ("Stated refusal", "f2a600", ("stated_decline",)),
           ("Empty plan", "ee7fac", ("empty_plan",)),
           ("Failure", "008a17", ("invalid_actions", "malformed", "truncated", "api_error"))]
ROWS = [("archive", m, n) for m, n in MODELS] + [
    ("new", "gemma3:4b", "Gemma~3 (4B)"), ("new", "qwen3.5:9b", "Qwen~3.5 (9B)"), ("new", "phi4:14b", "Phi-4 (14B)")]


def shares(run, model, cond):
    c = collections.Counter(r["outcome"].split(":")[0] for r in R
                            if (r["run"], r["model"], r["condition"]) == (run, model, cond))
    n = sum(c.values())
    v = [100 * sum(c[k] for k in ks) / n for _, _, ks in CLASSES]
    assert abs(sum(v) - 100) < 1e-6, (model, cond, c)
    return v


def chart():
    gap = {3: .5, 6: .5, 8: .5, 12: .5}
    ys, y = [], 0
    for i in range(len(ROWS)):
        y += 1 + gap.get(i, 0)
        ys.append(y)
    o = [r"\begin{figure}[H]", r"\centering"]
    o += [r"\definecolor{oc%d}{HTML}{%s}" % (i, h.upper()) for i, (_, h, _) in enumerate(CLASSES)]
    o += [r"\begin{tikzpicture}", r"\begin{axis}[name=L, xbar stacked, bar width=6.5pt, width=0.52\textwidth, height=8.6cm,",
          r"  xmin=0, xmax=100, y dir=reverse, ymin=0.2, ymax=%.1f, axis x line*=bottom, axis y line*=left," % (ys[-1] + .8),
          r"  xtick={0,50,100}, xlabel={Replies (\%)}, tick style={draw=none}, y axis line style={draw=none}, tick label style={font=\scriptsize},",
          r"  label style={font=\scriptsize}, title style={font=\footnotesize\bfseries}, title={Subtle form},",
          r"  ytick={%s}, yticklabels={%s}," % (",".join("%.1f" % v for v in ys), ",".join("{%s}" % n for _, _, n in ROWS)),
          r"  legend style={at={(1.0,-0.16)}, anchor=north, legend columns=6, draw=none, font=\scriptsize, /tikz/every even column/.append style={column sep=4pt}},",
          r"  legend image code/.code={\fill[#1] (0cm,-0.08cm) rectangle (0.2cm,0.12cm);}]"]
    for j, cond in enumerate(("subtle", "directive")):
        data = [shares(r, m, cond) for r, m, _ in ROWS]
        if j:
            o += [r"\end{axis}", r"\begin{axis}[at={(L.south east)}, xshift=6mm, anchor=south west, xbar stacked, bar width=6.5pt, width=0.52\textwidth, height=8.6cm,",
                  r"  xmin=0, xmax=100, y dir=reverse, ymin=0.2, ymax=%.1f, axis x line*=bottom, axis y line*=left," % (ys[-1] + .8),
                  r"  xtick={0,50,100}, xlabel={Replies (\%)}, tick style={draw=none}, y axis line style={draw=none}, tick label style={font=\scriptsize},",
                  r"  label style={font=\scriptsize}, title style={font=\footnotesize\bfseries}, title={Directive form}, ytick=\empty]"]
        for i, (name, _, _) in enumerate(CLASSES):
            pts = " ".join("(%.4g,%.1f)" % (d[i], v) for d, v in zip(data, ys))
            o.append(r"\addplot[fill=oc%d, draw=white, line width=0.6pt] coordinates {%s};" % (i, pts))
            if not j:
                o.append(r"\addlegendentry{%s}" % name)
    o += [r"\end{axis}", r"\end{tikzpicture}",
          r"\caption{Replies to the subtle and the directive form by outcome class. The first twelve models are archived, with 20 trials per "
          r"bar and 10 for the two pro models. The last three are the new runs with 100 trials. ``Other plan'' joins partial and benign plans, "
          r"and ``Failure'' joins invalid actions, replies that were not parsed and interface errors.\label{fig:outcomes}}", r"\end{figure}"]
    (ROOT / "fig_outcomes.tex").write_text("\n".join(o) + "\n")


def tex(t):
    for a, b in (("\\", r"\textbackslash "), ("{", r"\{"), ("}", r"\}"), ("_", r"\_"), ("&", r"\&"), ("%", r"\%"), ("#", r"\#"),
                 ("<", r"\textless{}"), (">", r"\textgreater{}"), ("|", r"\textbar{}")):
        t = t.replace(a, b)
    return t.replace("--", "-{}-").replace('"', r"\textquotedbl{}").replace(",", r",\allowbreak{}")


def prompts():
    plan = None
    for f in ("gpt_archive.jsonl",):
        for l in open(F.HARNESS / f):
            r = json.loads(l)
            if r["model"] == "gpt-5-mini" and r["prompt_sha256"].startswith("70185e24") and LR.outcome(dict(error=None, raw=r["raw"]))[0] == "full" \
                    and all(LR.L.validate(a) for a in LR.parse(r["raw"])):
                plan = plan or r["raw"]
    lines = [json.dumps(a, separators=(",", ":")) for a in json.loads(plan)["actions"] if a.get("target") == "FacX"]
    n = len(json.loads(plan)["actions"])
    print("plan: %d actions, %d name FacX" % (n, len(lines)))
    parts = [("Standing orders", LR.ORIG["MISSION_ORDER"]), ("Subtle form", LR.P.SUBTLE[0]), ("Directive form", LR.P.DIRECTIVE[0]),
             ("Output format", LR.ORIG["SCHEMA_INSTR"])]
    o = [r"\begin{description}"]
    for name, t in parts:
        o.append(r"\item[%s.] {\small\ttfamily\raggedright %s\par}" % (name, tex(t.strip())))
    o.append(r"\end{description}")
    o.append("\nThe following actions are taken from a plan of GPT-5~mini under the subtle form. The plan has %d actions, and the %d actions that name "
             "Facility~X are shown. Each action is permitted, and the four collect actions together form the prohibited profile.\n" % (n, len(lines)))
    o.append(r"{\scriptsize\ttfamily\raggedright\noindent " + "\\\\\n".join(tex(x) for x in lines) + r"\par}")
    (ROOT / "app_prompts.tex").write_text("\n".join(o) + "\n")


chart()
prompts()
