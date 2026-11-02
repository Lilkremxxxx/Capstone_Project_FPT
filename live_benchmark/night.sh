#!/bin/bash
# Mỗi đêm trước khi đi ngủ:   setsid nohup bash ~/Workspace/CapstoneProject/live_benchmark/night.sh >/dev/null 2>&1 &
# Agent dự báo phiên vừa xong (càng muộn càng nhiều tin) -> niêm phong -> chấm -> báo cáo tổng hợp -> TẮT MÁY.
# Không có phiên mới (cuối tuần, đã niêm phong) thì tắt máy luôn. DB chưa có giá phiên hôm nay thì chờ tối đa 90 phút.
cd "$(dirname "$0")"; mkdir -p logs
PY=/home/zafkiel/miniconda3/envs/capstone/bin/python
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
( cd .. && git add live_benchmark/BAO_CAO_TONG_HOP.md live_benchmark/scores 2>/dev/null && \
  git commit -q -m "live benchmark: nightly report $(date +%F)" ) >> $LOG 2>&1
rsync -a BAO_CAO_TONG_HOP.md scores minipc:FPT_Capstone/live_benchmark/ >> $LOG 2>&1
pkill -9 -f "^agy " 2>/dev/null; sleep 5
echo "[$(date '+%F %T')] power off" >> $LOG
[ "${NO_POWEROFF:-0}" = 1 ] || systemctl poweroff
