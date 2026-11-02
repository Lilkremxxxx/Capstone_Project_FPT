#!/usr/bin/env bash
# Chạy một job crawl (dùng cho systemd và chạy tay). Khóa flock theo job để không chạy chồng.
#   ./run.sh news|bctc|bctn|ohlcv [tham số thêm cho script]
#   AUTO_CRAWL_PY=/đường/dẫn/python  (mặc định: .venv của dự án)
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JOB="${1:?cần tên job: news|bctc|bctn|ohlcv}"; shift
PY="${AUTO_CRAWL_PY:-$HERE/../.venv/bin/python}"
[ -x "$PY" ] || PY="$HOME/.venv/bin/python"
# crawler gốc dùng datetime.fromtimestamp (giờ máy) cho publish_time; cố định giờ VN cả khi chạy tay
export TZ=Asia/Ho_Chi_Minh
mkdir -p "$HERE/logs"

# OHLCV đã có pipeline FinSTAR đầy đủ (crawl + đối chiếu + Postgres), có khóa và log riêng: gọi thẳng.
if [ "$JOB" = ohlcv ]; then
    export FINSTAR_EXPORT_DIR="${FINSTAR_EXPORT_DIR:-$HERE/../Data_Folder/Data_OHLC}"
    # dùng .env gốc (fin_cap); pg_common của finstar đọc finstar/.env bằng setdefault nên biến export ở đây được ưu tiên
    set -a; . "$HERE/../.env"; set +a
    exec "$HERE/../finstar/deploy/run_daily.sh" "$@"
fi

case "$JOB" in news|bctc|bctn) ;; *) echo "job không hợp lệ: $JOB"; exit 64 ;; esac
exec 9>"$HERE/logs/$JOB.lock"
if ! flock -n 9; then
    echo "Job $JOB đang chạy, bỏ qua."
    echo "$(date -Iseconds) $JOB rc=2 bỏ qua (lần trước chưa xong)" >> "$HERE/logs/run_status.log"
    exit 2
fi
LOG="$HERE/logs/${JOB}_$(date +%Y%m%d_%H%M%S).log"
find "$HERE/logs" -name "${JOB}_*.log" -mtime +60 -delete
cd "$HERE"
export PYTHONUNBUFFERED=1 PYTHONIOENCODING=utf-8
set +e
"$PY" "crawl_$JOB.py" "$@" 2>&1 | tee "$LOG"
RC=${PIPESTATUS[0]}
echo "$(date -Iseconds) $JOB rc=$RC log=$LOG" >> "$HERE/logs/run_status.log"
exit "$RC"
