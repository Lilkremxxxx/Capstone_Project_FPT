#!/bin/bash
# Một lệnh mỗi ngày giao dịch, sau 20:00 (giá phiên t đã có trên DB) và trước 09:00 phiên kế tiếp:
#   bash ~/Workspace/CapstoneProject/live_benchmark/run_day.sh            # t = phiên mới nhất trên DB
# Dự báo naive + Gemini (agy, web) cho phiên t -> niêm phong (sha256, git, minipc) -> chấm các phiên đã đủ 5 phiên sau.
set -e
cd "$(dirname "$0")"
exec 9>.run_day.lock; flock -n 9 || { echo "một lượt run_day khác đang chạy"; exit 0; }
mkdir -p logs
PY=${LB_PY:-/home/zafkiel/miniconda3/envs/capstone/bin/python}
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
$PY -c "import lib, sys; sys.exit('$T' not in {e['session'] for e in lib.ledger()})" && { echo "$T đã niêm phong"; exit 0; }
echo "== phiên $T =="
$PY predict_naive.py $T
if [[ ! "$T" < "2026-11-16" ]]; then
  # Từ phiên 16/11 Gemini chạy tối ngày t (run_evening.sh, nguồn trước 14:15 ngày t; PROTOCOL §8 16/11). Buổi sáng KHÔNG
  # được chạy lại Gemini (sẽ thấy tin qua đêm). Không có file từ tối qua: ghi gemini.json rỗng, mã thiếu = ĐI NGANG.
  [ -f predictions/$T/gemini.json ] || $PY -c "import json, lib; json.dump({'system': 'gemini (không chạy được tối ngày t)', 'session': '$T', 'predictions': [], 'n_expected': len(lib.UNIVERSE), 'wall_s': 0, 'error': 'run_evening.sh không ra file trước 22:30 ngày t'}, open('predictions/$T/gemini.json', 'w'), ensure_ascii=False, indent=1)"
else
$PY predict_gemini.py $T --model gemini-3.8-flash-high
# cả đợt 0 mã hợp lệ (vd. 26/10 agy tự cập nhật giữa lúc chạy: "Text file busy") mà còn giờ: chưa niêm phong, đợi 1 phút
# rồi gọi lại cả đợt; đợt mới chỉ bắt đầu trước 08:15 (còn 15 phút tới hạn 08:30). Bản raw hỏng giữ ở logs/.
n_gem() { $PY -c "import json; print(len(json.load(open('predictions/$T/gemini.json'))['predictions']))" 2>/dev/null || echo 0; }
try=1
while [ "$(n_gem)" = 0 ] && [ "$(date +%H%M)" -lt 0815 ]; do
  cp predictions/$T/gemini_raw.json logs/gemini_raw_${T}_try$try.json 2>/dev/null || true
  try=$((try + 1)); echo "gemini 0 mã: đợi 60 s rồi gọi lại cả đợt (lần $try)"; sleep 60
  $PY predict_gemini.py $T --model gemini-3.8-flash-high
done
fi
$PY seal.py $T
$PY score.py || true
