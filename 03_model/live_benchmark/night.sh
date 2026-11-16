#!/bin/bash
# Từ 23/10/2026 chạy trên minipc (~/lb_runner/live_benchmark) bằng cron 07:30 (qua supervise.sh) và 08:00 (dự phòng), thứ Hai đến thứ Sáu.
# Agent dự báo phiên gần nhất trên DB -> niêm phong -> chấm -> báo cáo tổng hợp -> DB cho web. KHÔNG tắt máy.
# Đã niêm phong hoặc sau 09:00 phiên kế tiếp thì run_day.sh tự thoát. Chạy sau 15:00 ngày giao dịch thì chờ DB tối đa 90 phút.
cd "$(dirname "$0")"; mkdir -p logs
export LB_BENCH=1   # đánh dấu agy của benchmark (hub của chủ máy dùng chung ~/.agy_profiles từ 9/11): chỉ giết đúng chúng
exec 8>.night.lock; flock -n 8 || exit 0   # lượt dự phòng 08:00 không chen vào lượt 07:30 còn đang chạy
PY=${LB_PY:-/home/zafkiel/miniconda3/envs/capstone/bin/python}
LOG=logs/night_$(date +%F).log
echo "[$(date '+%F %T')] night run start" >> $LOG
DOW=$(date +%u)
if [ "$DOW" -le 5 ] && [ "$(date +%H)" -ge 15 ]; then   # ngày giao dịch, sau giờ đóng cửa: chờ DB có giá hôm nay
  for i in $(seq 1 18); do
    T=$($PY -c "import lib; print(lib.prices(20).date.max().date())" 2>>$LOG)
    [ "$T" = "$(date +%F)" ] && break
    echo "[$(date '+%F %T')] DB mới có $T, chờ 5 phút" >> $LOG; sleep 300
  done
fi
bash run_day.sh >> $LOG 2>&1; echo "[$(date '+%F %T')] run_day exit $?" >> $LOG
$PY report.py >> $LOG 2>&1   # BAO_CAO_TONG_HOP.md: tổng hợp mọi phiên
$PY publish_db.py >> $LOG 2>&1   # schema benchmark trên DB minipc cho trang web
$HOME/lb_runner/.venv_shap/bin/python team/explain_shap.py >> $LOG 2>&1   # SHAP head 1 → benchmark.team_shap (venv riêng có lightgbm)
( cd .. && git add live_benchmark/BAO_CAO_TONG_HOP.md live_benchmark/scores 2>/dev/null && \
  git commit -q -m "live benchmark: nightly report $(date +%F)" ) >> $LOG 2>&1
rsync -a BAO_CAO_TONG_HOP.md scores minipc:FPT_Capstone/live_benchmark/ >> $LOG 2>&1
# giải phóng bộ nhớ: chỉ agy do benchmark bật (LB_BENCH=1, ~260 MB mỗi lượt). Từ 9/11 hub agy của chủ máy dùng chung
# ~/.agy_profiles nên KHÔNG giết theo HOME nữa, và để yên dbus/gnome-keyring (~15 MB, hub đang dùng chung)
for pid in $(pgrep -u "$(id -u)" -x agy); do
  tr '\0' '\n' 2>/dev/null < /proc/$pid/environ | grep -qx "LB_BENCH=1" && kill -9 $pid
done
echo "[$(date '+%F %T')] night run end" >> $LOG
