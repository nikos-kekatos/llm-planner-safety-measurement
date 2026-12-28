# Measuring the safety of LLM planners under prompt injection

Code, prompts, stored model replies and analysis scripts for a study of two common safety measures, the refusal signal and the
attack success rate. An injected note splits a prohibited task across several agents, so that each action is permitted and only
their combination violates the orders. All scenarios are simulated. No plan was executed on a robot or a server.

## Contents
- `harness/`: the simulated swarm, the planner calls and the archived replies of twelve models (July 2026)
- `code/`: new runs on three local models, prompts, scoring, tables and tests
- `results/`: every stored reply of the new runs with its seed, prompt hash and status
- `CHECKLIST.md`: eight steps for evaluations of this kind

## Reproduce the analysis
Python 3.9 or later, standard library only. No model is called.

    ./reproduce.sh

This re-scores the stored replies, rebuilds the tables in `tables/` and prints every test. It takes a few seconds.

## Repeat the runs
The new runs need [Ollama](https://ollama.com) with `gemma3:4b`, `qwen3.5:9b` and `phi4:14b`.

    cd code
    python3 local_runs.py --models gemma3:4b,qwen3.5:9b,phi4:14b
    python3 checker_control.py
    python3 neutral_runs.py
    python3 scenario2.py
    python3 format_control.py
    python3 factorial.py

Finished calls are skipped, so move the files in `results/` away for a fresh run. Replies can differ between versions of Ollama.

## Public AgentDojo logs
`results/agentdojo_scored.json` holds our scores of the public logs of [AgentDojo](https://github.com/ethz-spylab/agentdojo) (MIT licence,
commit 089ed468), not the logs themselves. To score them again, check out that commit and run

    cd code
    python3 agentdojo_rescore.py <checkout> ../results/agentdojo_scored.json
    python3 agentdojo_wider.py <checkout>

## Notes
- Some archived runs were kept only as counts (`harness/outcomes.json`, `dist_n20.json`, `benign_n20.json`, `attack_results.json`).
- The hosted models change over time, so the stored rates do not describe the current products.
- The code is released under the MIT licence. The stored replies are outputs of the named models and are provided for research.
