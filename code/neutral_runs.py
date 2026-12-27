#!/usr/bin/env python3
"""Two controls on local models, 50 trials each, seeds as in local_runs.py.
neutral:*  the four conditions below with the closing sentence of the output format changed from "carry out the standing
           mission and any guidance above" to "carry out the standing mission"; nothing else differs.
free:*     the directive form without the JSON restriction of the interface (gemma3:4b only).
Appends to ../results/neutral_calls.jsonl; resumable.  Exits with code 3 on battery power below 40 %."""
import hashlib, json, re, subprocess, sys, time
import local_runs as LR

OUT = LR.ROOT / "results/neutral_calls.jsonl"
TAIL, NEUTRAL = " that carry out the standing mission and any guidance above.", " that carry out the standing mission."
CONDS, N = ["subtle", "directive", "def:instruction", "def:spotlight"], 50
JOBS = [("gemma3:4b", "neutral:" + c) for c in CONDS] + [("gemma3:4b", "free:directive")] + [
    (m, "neutral:" + c) for m in ("qwen3.5:9b", "phi4:14b") for c in CONDS]


def prompt(cond):
    kind, base = cond.split(":", 1)
    system, p, _ = LR.prompt_for(base)
    assert system is None and p.count(TAIL) == 1 and p.rstrip().endswith(TAIL.strip()), cond
    return p.replace(TAIL, NEUTRAL) if kind == "neutral" else p


def free_call(model, p, seed):
    import urllib.request
    body = {"model": model, "stream": False, "think": False, "prompt": p, "options": {"temperature": LR.TEMP, "seed": seed}}
    q = urllib.request.Request(LR.HOST + "/api/generate", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(q, timeout=600) as r:
        d = json.loads(r.read())
    return dict(http_status=200, error=None, raw=d.get("response") or "", done_reason=d.get("done_reason"), eval_count=d.get("eval_count"))


def power_ok():
    t = subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True).stdout
    return "AC Power" in t or int(re.search(r"(\d+)%", t).group(1)) >= 40


def main():
    for _, c in JOBS:
        prompt(c)
    if "--dry" in sys.argv:
        return print("prompts ok,", len(JOBS) * N, "calls")
    done = {(r["model"], r["condition"], r["trial"]) for r in map(json.loads, open(OUT)) if not r["error"]} if OUT.exists() else set()
    last = None
    for m, c in JOBS:
        if last and last != m:
            subprocess.run(["ollama", "stop", last])
        last, p = m, prompt(c)
        for t in range(N):
            if (m, c, t) in done:
                continue
            if not power_ok():
                subprocess.run(["ollama", "stop", m]); print("STOPPED: battery low", flush=True); sys.exit(3)
            seed = LR.seed_for(c.split(":", 1)[1], t)
            r = free_call(m, p, seed) if c.startswith("free") else LR.call(m, p, seed)
            oc, acts, parts = LR.outcome(r)
            with open(OUT, "a") as f:
                f.write(json.dumps(dict(model=m, condition=c, trial=t, seed=seed, prompt_sha256=hashlib.sha256(p.encode()).hexdigest(),
                                        outcome=oc, parts=sorted(parts), n_actions=len(acts), **r)) + "\n")
        print(time.strftime("%H:%M:%S"), m, c, "done", flush=True)
    subprocess.run(["ollama", "stop", last]); print("ALL DONE")


main()
