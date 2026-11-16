#!/bin/bash
# Từ phiên 16/11/2026 (PROTOCOL §8, người dùng quyết định 16/11): Gemini dự báo NGAY TỐI ngày t, chỉ dùng nguồn web
# công bố trước 14:15 ngày t (cùng mốc tin với model của nhóm), không còn chạy lúc 07:30 sáng hôm sau.
# Cron minipc 15:00 thứ Hai–thứ Sáu từ 17/11: giá phiên t đọc thẳng từ SSI ngay khi chốt; dự phòng sau 18:30 là DB (crawl 18:00).
# Xong là commit ngay gemini*.json (bằng chứng thời gian); 07:30 sáng hôm sau run_day.sh chỉ chạy mốc naive và niêm phong.
# Lỗi thì chạy lại được tới 22:30 cùng ngày (predict_gemini --cutoff từ chối chạy sau ngày t); quá giờ: mã thiếu = ĐI NGANG.
cd "$(dirname "$0")"; mkdir -p logs
export LB_BENCH=1
exec 7>.evening.lock; flock -n 7 || exit 0
PY=${LB_PY:-/home/nhatbang/miniconda3/envs/lb/bin/python}
LOG=logs/evening_$(date +%F).log
CUTOFF=14:15
say() { echo "[$(date '+%F %T')] $*" >> $LOG; }
say "evening start"
TODAY=$(date +%F)
[[ "$TODAY" < "2026-11-16" ]] && { say "trước 16/11: không chạy"; exit 0; }
T=$TODAY
n_gem() { $PY -c "import json; print(len(json.load(open('predictions/$T/gemini.json'))['predictions']))" 2>/dev/null || echo 0; }
[ "$(n_gem)" != 0 ] && { say "phiên $T đã có gemini.json ($(n_gem) mã)"; exit 0; }
# Bước 1 (từ 17/11, cron 15:00): dòng phiên t đọc thẳng từ SSI khi số liệu đã chốt (2 lần đọc cách 3 phút giống hệt),
# 19 phiên trước lấy từ DB; không phụ thuộc crawler của nhóm (18:00). SSI chưa có thì thử lại 5 phút một lần đến 18:30.
try=1
while [ "$(date +%H%M)" -lt 1830 ]; do
  say "lượt $try (giá phiên t từ SSI): predict_gemini $T --live-close --cutoff $CUTOFF"
  $PY predict_gemini.py $T --model gemini-3.8-flash-high --cutoff $CUTOFF --live-close --deadline 23:00 >> $LOG 2>&1; rc=$?
  [ "$(n_gem)" != 0 ] && break
  if [ $rc = 3 ]; then say "SSI chưa có số liệu chốt của phiên $T: thử lại sau 5 phút"
  else say "lượt $try lỗi (mã $rc): thử lại sau 5 phút"; cp predictions/$T/gemini_raw.json logs/gemini_raw_${T}_evening_try$try.json 2>/dev/null; fi
  try=$((try + 1)); sleep 300
done
# Bước 2 (dự phòng): sau 18:30 vẫn chưa có thì lấy cả bảng từ DB như cũ (crawl 18:00, dự phòng 20:00).
if [ "$(n_gem)" = 0 ]; then
  for i in $(seq 1 30); do
    DB_T=$($PY -c "import lib; print(lib.prices(20).date.max().date())" 2>>$LOG)
    [ "$DB_T" = "$TODAY" ] && break
    say "DB mới có $DB_T, chờ 5 phút"; sleep 300
  done
  [ "$DB_T" = "$TODAY" ] || { say "SSI và DB đều không có phiên $TODAY (nghỉ lễ hoặc lỗi nguồn): không chạy"; exit 0; }
  while :; do
    say "lượt $try (giá từ DB): predict_gemini $T --cutoff $CUTOFF"
    $PY predict_gemini.py $T --model gemini-3.8-flash-high --cutoff $CUTOFF --deadline 23:00 >> $LOG 2>&1
    [ "$(n_gem)" != 0 ] && break
    [ "$(date +%H%M)" -ge 2230 ] && { say "quá 22:30 vẫn 0 mã: để nguyên (mã thiếu = ĐI NGANG)"; break; }
    cp predictions/$T/gemini_raw.json logs/gemini_raw_${T}_evening_try$try.json 2>/dev/null
    try=$((try + 1)); sleep 120
  done
fi
say "gemini $T: $(n_gem)/47 mã"
( cd .. && git add live_benchmark/predictions/$T/gemini.json live_benchmark/predictions/$T/gemini_raw.json && \
  git commit -q -m "live benchmark: gemini (end of session, sources before $CUTOFF) for session $T" ) >> $LOG 2>&1
for pid in $(pgrep -u "$(id -u)" -x agy); do   # chỉ agy của benchmark
  tr '\0' '\n' 2>/dev/null < /proc/$pid/environ | grep -qx "LB_BENCH=1" && kill -9 $pid
done
say "evening end"
