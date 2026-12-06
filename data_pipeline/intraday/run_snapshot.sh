#!/bin/bash
# Chụp nến 1 phút lúc 14:46 (cron minipc, T2–T6). Log: snapshot.log, snapshot_stdout.log
cd "$(dirname "$0")"
"${FINSTAR_PY:-$HOME/FPT_Capstone/finstar/.venv/bin/python}" snapshot_1445.py >> snapshot_stdout.log 2>&1
