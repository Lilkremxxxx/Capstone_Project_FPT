#!/usr/bin/env bash
# Cài các timer crawl vào systemd --user (máy đã bật linger nên chạy cả khi không đăng nhập). Không cần sudo.
#   ./install.sh            cài + bật 4 timer, tắt timer cũ capstone-crawler (trỏ vào crawler_Data đã xóa, đang lỗi)
#   ./install.sh --remove   gỡ các timer auto-crawl
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST="$HOME/.config/systemd/user"
TIMERS="auto-crawl-ohlcv.timer auto-crawl-news.timer auto-crawl-bctc.timer auto-crawl-bctn.timer"

if [ "${1:-}" = --remove ]; then
    systemctl --user disable --now $TIMERS || true
    (cd "$DEST" && rm -f auto-crawl@.service $TIMERS)
    systemctl --user daemon-reload
    exit 0
fi

chmod +x "$HERE/run.sh"
# cùng thứ tự với run.sh: AUTO_CRAWL_PY, .venv dự án, rồi ~/.venv dùng chung (AGENTS.md)
PY="${AUTO_CRAWL_PY:-$HERE/../.venv/bin/python}"
[ -x "$PY" ] || PY="$HOME/.venv/bin/python"
[ -x "$PY" ] || { echo "Không thấy python của venv (.venv dự án hoặc ~/.venv)"; exit 1; }
"$PY" -m pip install -q -r "$HERE/requirements.txt"
mkdir -p "$DEST"
cp "$HERE"/systemd/auto-crawl@.service "$HERE"/systemd/auto-crawl-*.timer "$DEST/"
systemctl --user daemon-reload
systemctl --user disable --now capstone-crawler.timer 2>/dev/null || true
systemctl --user enable --now $TIMERS
systemctl --user list-timers 'auto-crawl-*' --no-pager
echo "Lưu ý: crontab còn dòng FinSTAR 18:00/20:00 -> chạy trùng timer ohlcv (flock bỏ qua lần sau). Xóa bằng: crontab -e"
