#!/bin/bash
# Fact chain of ground truth v12 on snapshot_ext / work_ext (no LLM, no layer 2). Usage: run_chain.sh [first_step]
set -euo pipefail
H="$(cd "$(dirname "$0")" && pwd)"
PY=${PY:-$HOME/FPT_Capstone/.venv/bin/python}
export GT_SNAPSHOT=${GT_SNAPSHOT:-snapshot_ext} GT_WORK=${GT_WORK:-work_ext} PYTHONPATH=.
cd "$H/scripts"
STEPS=(02_tech_bctc v6_news v6_esg v7_esg_quality ref_sbv_policy_rates v7_feat_bctc v7_feat_ohlcv v7_feat_market
       v7_feat_news v7_feat_sector v7_feat_esg v7_memory 06_layer1 patch_v11_v12 21_risk_facts 08_selector)
start=${1:-${STEPS[0]}}
go=0
for s in "${STEPS[@]}"; do
  [[ $s == "$start" ]] && go=1
  [[ $go == 1 ]] || continue
  t0=$(date +%s)
  echo "[$(date '+%F %T')] $s" >&2
  "$PY" "$s.py" 2>&1 | tail -n 5
  echo "[$(date '+%F %T')] $s done in $(( $(date +%s) - t0 ))s" >&2
done
