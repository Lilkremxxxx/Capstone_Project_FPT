#!/bin/bash
# Một lệnh mỗi ngày giao dịch, sau 20:00 (giá phiên t đã có trên DB) và trước 09:00 phiên kế tiếp:
#   bash ~/Workspace/CapstoneProject/live_benchmark/run_day.sh            # t = phiên mới nhất trên DB
# Dự báo naive + Gemini (agy, web) cho phiên t -> niêm phong (sha256, git, minipc) -> chấm các phiên đã đủ 5 phiên sau.
set -e
cd "$(dirname "$0")"
exec 9>.run_day.lock; flock -n 9 || { echo "một lượt run_day khác đang chạy"; exit 0; }
exec 9>.run_day.lock; flock -n 9 || { echo "một lượt run_day khác đang chạy"; exit 0; }
mkdir -p logs
PY=/home/zafkiel/miniconda3/envs/capstone/bin/python
T=$($PY -c "import lib; print(lib.prices(20).date.max().date())")
NOW_D=$(date +%F); NOW_H=$(date +%H)
# phải là phiên vừa xong: t = hôm nay (sau 15:00), hoặc t trước hôm nay mà chưa tới 09:00 của ngày làm việc kế tiếp t
NEXT=$($PY -c "import pandas as pd; print((pd.Timestamp('$T') + pd.offsets.BDay(1)).date())")
if [ "$T" = "$NOW_D" ]; then
  [ "$NOW_H" -ge 15 ] || { echo "phiên $T chưa đóng cửa"; exit 1; }
elif [[ "$NOW_D" < "$NEXT" ]] || { [ "$NOW_D" = "$NEXT" ] && [ "$NOW_H" -lt 9 ]; }; then
  :
else
  echo "DB mới nhất là $T nhưng phiên kế tiếp ($NEXT) đã/đang diễn ra: không dự báo muộn. Chờ DB cập nhật (cron 18:00/20:00)."; exit 1
fi
[ -f predictions/$T/gemini.json ] && grep -q "\"session\": \"$T\"" ledger.jsonl 2>/dev/null && { echo "$T đã niêm phong"; exit 0; }
echo "== phiên $T =="
$PY predict_naive.py $T
$PY predict_gemini.py $T --model gemini-3.8-flash-high
$PY seal.py $T
$PY score.py || true
