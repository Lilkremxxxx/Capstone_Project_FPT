#!/usr/bin/env bash
# Chạy pipeline FinSTAR hằng ngày trên minipc (Linux). Khóa flock để không chạy chồng hai lần.
#   FINSTAR_PY=/đường/dẫn/python  (mặc định: .venv/bin/python trong thư mục dự án)
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PY="${FINSTAR_PY:-$ROOT/.venv/bin/python}"
mkdir -p "$ROOT/logs"
exec 9>"$ROOT/logs/daily.lock"
if ! flock -n 9; then
    echo "Đang có lần chạy khác, bỏ qua."
    exit 2
fi
cd "$ROOT"
exec "$PY" daily.py "$@"
