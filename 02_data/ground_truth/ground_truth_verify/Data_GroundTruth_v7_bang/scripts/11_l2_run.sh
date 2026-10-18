#!/bin/bash
# Layer-2 pilot runner: batches round-robin over agy accounts, each account sequential, accounts in parallel.
# usage: scripts/11_l2_run.sh acc1 acc2 acc4 acc5 acc6      (outputs: data/work/l2_pilot/out/batch_XX.json)
set -u
G="$(cd "$(dirname "$0")/.." && pwd)"
P="$G/data/work/l2_pilot"; mkdir -p "$P/out" "$P/logs"
ACCS=("$@"); N=${#ACCS[@]}
run_account() {
  local acc=$1 k=$2
  for req in "$P"/requests/batch_*.json; do
    local b; b=$(basename "$req" .json); local i=$((10#${b#batch_}))
    (( i % N == k )) || continue
    [ -s "$P/out/$b.json" ] && continue                       # resume: skip finished batches
    local t0; t0=$(date +%s)
    timeout 1500 agy-ask "$acc" "$(cat "$G/worker_prompts/l2_writer.md")

Task: write the file $b.json in the current directory.

INPUT JSON:
$(cat "$req")" --mode accept-edits --cwd "$P/out" --max 400 > "$P/logs/$b.$acc.txt" 2>&1
    echo "$b $acc exit=$? seconds=$(( $(date +%s) - t0 )) bytes=$(stat -c %s "$P/out/$b.json" 2>/dev/null || echo 0)" >> "$P/logs/runs.txt"
  done
}
for k in "${!ACCS[@]}"; do run_account "${ACCS[$k]}" "$k" & done
wait
echo "finished: $(ls "$P"/out/batch_*.json 2>/dev/null | wc -l) / $(ls "$P"/requests/batch_*.json | wc -l) batches"
