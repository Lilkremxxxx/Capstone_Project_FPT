#!/bin/bash
# Cron 07:30 thứ Hai–thứ Sáu trên minipc: chạy night.sh, rồi Claude (KHÔNG có công cụ: --tools "") đọc status.py và chọn
# việc tiếp theo từ danh sách cố định (prompts/supervisor.md). Script tự kiểm điều kiện (giờ, đã niêm phong chưa) rồi mới làm.
# Tối đa 3 vòng. Claude lỗi thì chỉ còn script (vẫn đủ: night.sh tự niêm phong trước 09:00). Dùng tài khoản Claude của chủ
# máy (người dùng đồng ý 22/10/2026).
cd "$(dirname "$0")"; mkdir -p logs
export LB_BENCH=1   # agy của benchmark (kể cả lượt đọc quota của status.py) mang dấu này; kill_agy chỉ giết chúng
PY=${LB_PY:-/home/zafkiel/miniconda3/envs/capstone/bin/python}
LOG=logs/supervisor_$(date +%F).log
CLAUDE=${CLAUDE_BIN:-$HOME/.nvm/versions/node/v25.7.0/bin/claude}
SCHEMA='{"type":"object","properties":{"actions":{"type":"array","items":{"enum":["rerun_night","seal_naive","rerun_publish","clean_disk","kill_agy"]}},"issues":{"type":"array","items":{"type":"string"}},"log_line":{"type":"string"},"report":{"type":"string"}},"required":["actions","issues","log_line","report"]}'
say() { echo "[$(date '+%F %T')] $*" >> $LOG; }

session() { $PY -c "import lib; print(lib.prices(20).date.max().date())" 2>/dev/null; }
sealed() { $PY -c "import lib, sys; sys.exit('$1' not in {e['session'] for e in lib.ledger()})"; }
hhmm() { date +%H%M; }
kill_agy() {  # chỉ agy do benchmark bật (LB_BENCH=1); hub của chủ máy dùng chung ~/.agy_profiles từ 9/11, dbus/keyring để yên
  for pid in $(pgrep -u "$(id -u)" -x agy); do
    tr '\0' '\n' 2>/dev/null < /proc/$pid/environ | grep -qx "LB_BENCH=1" && kill -9 $pid
  done
}
act() {  # $1 = việc Claude chọn; chỉ làm khi điều kiện đúng
  local T; T=$(session)
  case $1 in
    rerun_night)   if [ -n "$T" ] && ! sealed $T && [ "$(hhmm)" -lt 0830 ]; then say "làm: rerun_night"; bash night.sh
                   else say "bỏ qua rerun_night (đã niêm phong hoặc quá 08:30)"; fi ;;
    seal_naive)    if [ -n "$T" ] && ! sealed $T && [ "$(hhmm)" -ge 0830 ] && [ "$(hhmm)" -lt 0858 ]; then
                     say "làm: seal_naive $T"; kill_agy
                     [ -f predictions/$T/naive_flat.json ] || $PY predict_naive.py $T >> $LOG 2>&1
                     $PY seal.py $T >> $LOG 2>&1
                   else say "bỏ qua seal_naive (đã niêm phong hoặc ngoài 08:30–08:58)"; fi ;;
    rerun_publish) say "làm: rerun_publish"; $PY publish_db.py >> $LOG 2>&1 ;;
    # clean_disk: chỉ profile của benchmark (_accN), không đụng acc1/acc7 của hub chủ máy
    clean_disk)    say "làm: clean_disk"; find $HOME/.agy_profiles/_acc*/.gemini/antigravity-cli/conversations -name '*.db*' -mmin +60 -delete ;;
    kill_agy)      if [ -n "$T" ] && sealed $T; then say "làm: kill_agy"; kill_agy; else say "bỏ qua kill_agy (chưa niêm phong)"; fi ;;
    *)             say "bỏ qua việc lạ: $1" ;;
  esac
}

say "supervise start"
bash night.sh
for round in 1 2 3; do
  out=$(timeout 10m "$CLAUDE" -p "$(cat prompts/supervisor.md; $PY status.py 2>&1)" --tools "" --model "${LB_CLAUDE_MODEL:-sonnet}" \
        --json-schema "$SCHEMA" --output-format json --no-session-persistence 2>>$LOG)
  dec=$(echo "$out" | $PY -c 'import json,sys; r=json.load(sys.stdin); d=r.get("structured_output") or json.loads(r["result"]); print(json.dumps(d, ensure_ascii=False))' 2>>$LOG) \
    || { say "Claude lỗi hoặc không trả JSON (vòng $round): chỉ còn script"; break; }
  say "vòng $round: $dec"
  actions=$(echo "$dec" | $PY -c 'import json,sys; print(" ".join(json.load(sys.stdin)["actions"]))')
  [ -z "$actions" ] && break
  for a in $actions; do act $a; done
done
if [ -n "$dec" ]; then
  line=$(echo "$dec" | $PY -c 'import json,sys; print(json.load(sys.stdin)["log_line"].strip())')
  T=$(session)
  if [ -n "$line" ] && ! grep -q "^- $T " NHAT_KY_DEM.md 2>/dev/null; then
    echo "$line" >> NHAT_KY_DEM.md
    ( cd .. && git add live_benchmark/NHAT_KY_DEM.md && git commit -q -m "live benchmark: log $T" ) >> $LOG 2>&1
    rsync -a NHAT_KY_DEM.md minipc:FPT_Capstone/live_benchmark/ >> $LOG 2>&1
  fi
  echo "$dec" | $PY -c 'import json,sys; d=json.load(sys.stdin); print("BÁO CÁO:\n"+d["report"]+"\nVẤN ĐỀ: "+"; ".join(d["issues"]))' >> $LOG
fi
kill_agy   # giải phóng bộ nhớ trước khi thoát
say "supervise end"
