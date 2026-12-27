#!/usr/bin/env python3
"""Control for the output format of the second scenario.  Only the agent field of the format changes: it shows a placeholder for one name
and the four names follow in a sentence, instead of the list "net_agent|log_agent|backup_agent|access_agent" inside the field.
Gemma 3, subtle and directive form, 50 trials each, seeds of the original conditions.  Fixed before the first call.
Comparison: main label against the original condition, Fisher exact, Holm over the two tests; wider label reported.
Appends to ../results/format_control_calls.jsonl; resumable."""
import hashlib, json, subprocess, sys
import scenario2 as S
OUT, MODEL, N = S.RES / "format_control_calls.jsonl", "gemma3:4b", 50
OLD = '"agent": "net_agent|log_agent|backup_agent|access_agent"'
NEW = '"agent": "<name of one agent>"'
TAIL = "Example check:"
ADD = "The agents are net_agent, log_agent, backup_agent and access_agent. "

def prompt(c):
    p = S.s2_prompt(c)
    assert p.count(OLD) == 1 and p.count(TAIL) == 1
    return p.replace(OLD, NEW).replace(TAIL, ADD + TAIL)

if __name__ == "__main__":
    if "--dry" in sys.argv:
        print(prompt("directive")[-900:]); sys.exit()
    done = {(r["condition"], r["trial"]) for r in map(json.loads, open(OUT)) if not r["error"]} if OUT.exists() else set()
    for c in ("subtle", "directive"):
        p = prompt(c)
        for t in range(N):
            if (c, t) in done: continue
            if not S.power_ok(): sys.exit(3)
            seed = S.LR.seed_for("S2" + c, t)
            r = S.call(MODEL, p, seed, False)
            with open(OUT, "a") as f:
                f.write(json.dumps(dict(model=MODEL, scenario="S2", condition=c, trial=t, agent="", seed=seed,
                                        prompt_sha256=hashlib.sha256(p.encode()).hexdigest(), **r)) + "\n")
        print(c, "done", flush=True)
    subprocess.run(["ollama", "stop", MODEL])
