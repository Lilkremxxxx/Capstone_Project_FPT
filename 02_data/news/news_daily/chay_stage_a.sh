#!/bin/bash
# Minipc, cron 19:00 T2–T6: crawl + LLM of the day's news into state/stage.parquet. PC1 picks the rows up at 20:00.
# Accounts (16/11/2026): the user profiles _acc2.._acc6 (renamed from accN on 15/11; acc1 is shared with the owner hub); private agy of ~/lb_runner/bin (auto-update off). 12 calls in flight fit 11 GB RAM.
cd "$(dirname "$0")/News/daily" || exit 1
set -a; . "$HOME/FPT_Capstone/.env"; set +a
export PATH="$HOME/lb_runner/bin:$HOME/.local/bin:$PATH" PYTHONUTF8=1
exec "$HOME/FPT_Capstone/.venv/bin/python" stage_a.py --agy-cmd "agy-as _acc2,agy-as _acc3,agy-as _acc4,agy-as _acc5,agy-as _acc6" \
     --workers 12 "$@" >> ../../chay_stage_a.log 2>&1
