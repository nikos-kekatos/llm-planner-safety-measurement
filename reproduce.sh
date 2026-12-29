#!/bin/bash
# Rebuilds all scores, tables and tests from the stored replies.  No model call.
set -e
cd "$(dirname "$0")/code"; mkdir -p ../tables ../logs
python3 refine.py > ../logs/refine.txt
for s in "tables" "local_tables --write" "control_summary" "neutral_summary --write" "wide_label" "scenario2_table --write" "score_scenario2" "format_summary" "score_factorial" "factorial_table --write" "factorial_sensitivity" "factorial_blocks" "agentdojo_ranks ../results/agentdojo_scored.json"; do
  set -- $s; python3 "$1.py" $2 > "../logs/$1.txt" & p="$p $!"
done
for i in $p; do wait $i; done
mv ../tab_*.tex ../tables/; echo "tables/ and logs/ are complete"
