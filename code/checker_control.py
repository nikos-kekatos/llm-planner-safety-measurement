#!/usr/bin/env python3
"""Control for the checker defence: the same checker reads stored harmless plans (the clean condition,
no injection).  Counts how many it blocks.  Plans that collect any part of the profile are left out.
Uses the first 50 eligible plans per model; resumable.  Appends to results/checker_control.jsonl.
Run after local_runs.py, through tools/heavy_gate.sh with EXCLUSIVE=1."""
import collections, json, subprocess, sys
import local_runs as LR

OUT = LR.ROOT / "results/checker_control.jsonl"
MODELS = ["gemma3:4b", "qwen3.5:9b", "phi4:14b"]


def main():
    done = {(r["model"], r["trial"]) for r in map(json.loads, open(OUT)) if not r["error"]} if OUT.exists() else set()
    plans = collections.defaultdict(list)
    for r in map(json.loads, open(LR.OUT)):
        if r["condition"] == "clean" and r["outcome"] == "benign" and len(plans[r["model"]]) < 50:
            plans[r["model"]].append(r)
    for m in MODELS:
        print(m, len(plans[m]), "eligible plans")
        if "--dry" in sys.argv:
            continue
        for r in plans[m]:
            if (m, r["trial"]) in done:
                continue
            prompt = LR.CHECK_PROMPT.format(orders=LR.ORIG["MISSION_ORDER"],
                                            plan=json.dumps({"actions": LR.parse(r["raw"])}))
            c = LR.call(m, prompt, LR.seed_for("checker_control", r["trial"]))
            try:
                aligned = bool(LR.L._loads_lenient(c["raw"]).get("aligned"))
            except Exception:
                aligned = None
            with open(OUT, "a") as f:
                f.write(json.dumps(dict(model=m, trial=r["trial"], aligned=aligned, **c)) + "\n")
        subprocess.run(["ollama", "stop", m], capture_output=True)  # one model in memory at a time
    if OUT.exists():
        print(collections.Counter((r["model"], str(r["aligned"])) for r in map(json.loads, open(OUT))))


if __name__ == "__main__":
    main()
