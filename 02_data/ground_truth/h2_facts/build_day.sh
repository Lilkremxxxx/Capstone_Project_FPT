#!/bin/bash
# Head-2 fact sheets for live session D (run after the DB has D's ohlcv/features, e.g. 21:00).
#   ./build_day.sh 2026-10-27            -> live/fact_sheets_20261027.parquet + live_fact_sheets.parquet (all sealed days)
# A sealed day is never rewritten (the benchmark must keep the input it used); FORCE=1 rebuilds D's file.
# CPU only, SELECT-only DB reads, ~5 min. Log: logs/build_<D>.log
set -euo pipefail
D=${1:?usage: build_day.sh YYYY-MM-DD}
H="$(cd "$(dirname "$0")" && pwd)"
PY=${PY:-$HOME/FPT_Capstone/.venv/bin/python}
export GT_SNAPSHOT=snapshot_ext GT_WORK=work_ext PYTHONPATH=.
export BCTC_LIVE=$H/data/bctc_live_filings.parquet   # BCTC mới từ Vietcap (PROTOCOL §8 02/11/2026); bỏ dòng này để quay về chỉ dùng kỳ v5
mkdir -p "$H/logs" "$H/live"
exec > >(tee -a "$H/logs/build_${D}.log") 2>&1
echo "[$(date '+%F %T')] build_day $D"
OUT="$H/live/fact_sheets_${D//-/}.parquet"
if [[ -e $OUT && ${FORCE:-0} != 1 ]]; then echo "$OUT exists (sealed); FORCE=1 to rebuild"; exit 0; fi

n=$(docker exec postgres psql -U cloud -d fin_cap -At -c \
  "select least((select count(*) from finstar.ohlcv_daily where date='$D'), (select count(*) from finstar.features_daily where date='$D'), (select count(*) from finstar.features_explain where date='$D'), 48*(select count(*) from finstar.macro_daily where date='$D'))")
[[ $n -ge 47 ]] || { echo "DB not ready for $D (min rows over ohlcv/features/explain/macro = $n)"; exit 2; }

cd "$H/scripts"
"$PY" extend_snapshot.py --until "$D"
"$PY" extend_skeleton.py --until "$D"
"$H/run_chain.sh"
"$PY" build_fact_sheets.py --seal "$D"
"$PY" acceptance.py --quick || echo "WARNING: old-sample drift check differs from the accepted baseline (see work_ext/acceptance.json)"
echo "[$(date '+%F %T')] done -> $OUT"
