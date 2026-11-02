#!/bin/bash
# Cho Claude giám sát: chờ tối đa N phút (mặc định 8) tới khi night.sh xong, rồi in tình trạng.
#   bash wait_run.sh 8
cd "$(dirname "$0")"
end=$(( $(date +%s) + 60 * ${1:-8} ))
running() { ! flock -n .night.lock true; }
while running && [ "$(date +%s)" -lt "$end" ]; do sleep 20; done
echo "== $(date '+%T') night.sh $(running && echo 'ĐANG CHẠY' || echo 'KHÔNG CHẠY')"
echo "agy của benchmark đang chạy: $(for p in $(pgrep -u "$(id -u)" -x agy); do tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^HOME=$HOME/.agy_profiles/" && echo $p; done | wc -l)"
tail -n 12 logs/night_$(date +%F).log 2>/dev/null
