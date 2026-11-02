"""Chạy toàn bộ pipeline FinSTAR cho phiên đã chốt gần nhất. Dùng trên minipc (xem deploy/).

    python daily.py            # chạy đầy đủ
    python daily.py --only ohlcv_pipeline   # chỉ một bước (để chạy lại khi lỗi)

Thứ tự (dừng ở bước đầu tiên lỗi, không xuất dữ liệu nửa vời):
  1. ohlcv_incremental   Vietcap + SSI: lấy các phiên mới đến phiên đã chốt
  2. ohlcv_build         gộp cache, đối chiếu 2 nguồn (reconcile); dừng nếu mã thiếu phiên gần nhất
  3. ohlcv_validate      kiểm tra file đầu vào
  4. ohlcv_pipeline      đặc trưng, nhãn, mẫu, tập chia
  5. ohlcv_acceptance    nghiệm thu (có chạy lần 2 để kiểm tra tái lập)
  6. macro_pipeline      dữ liệu vĩ mô, ghép theo thời điểm công bố
  7. export_db           xuất bảng CSV/SQLite (kiểm tra số liệu trước khi xuất)

Kết quả: logs/daily_<ngày>.log (đầu ra từng bước), logs/run_status.json (lịch sử các lần chạy, mã thoát).
Mã thoát: 0 nếu đủ mọi bước; 1 nếu một bước lỗi; 2 nếu đang có lần chạy khác (không thay đổi gì).
"""
import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.abspath(__file__))
OHLCV, MACRO = os.path.join(ROOT, "ohlcv"), os.path.join(ROOT, "macro")
LOGS = os.path.join(ROOT, "logs")
VN_TZ = timezone(timedelta(hours=7))
PY = sys.executable

# (tên, thư mục chạy, lệnh, bắt buộc). Bước không bắt buộc lỗi thì ghi nhận (warnings) và chạy tiếp:
# nguồn macro bị chặn hoặc đổi cấu trúc thì pipeline macro dùng cache cũ và gắn cờ stale (source_status.json).
STEPS = [
    ("ohlcv_incremental", OHLCV, [PY, "-m", "datafetch.incremental"], True),
    ("ohlcv_build", OHLCV, [PY, "-m", "datafetch.run"], True),
    ("ohlcv_validate", OHLCV, [PY, "validate_ohlcv.py"], True),
    ("ohlcv_pipeline", OHLCV, [PY, "-m", "pipeline.run"], True),
    ("ohlcv_acceptance", OHLCV, [PY, "-m", "pipeline.acceptance"], True),
    ("macro_refresh_vcb", MACRO, [PY, "-m", "pipeline_macro.sources.vcb", "--backfill", "--out", "out_macro/"], False),
    ("macro_refresh_moit", MACRO, [PY, "-m", "pipeline_macro.sources.moit_fill", "--out", "out_macro/"], False),
    ("macro_pipeline", MACRO, [PY, "-m", "pipeline_macro.run",
                               "--ohlcv", "../ohlcv/data/ohlcv_vn_2020_now_final.csv",
                               "--samples", "../ohlcv/out/samples_index.parquet", "--out", "out_macro/"], True),
    ("export_db", ROOT, [PY, "export_db.py"], True),
    ("pg_import", ROOT, [PY, "pg_import.py"], True),
    ("pg_verify", ROOT, [PY, "pg_verify.py"], True),
]
KEEP_LOG_DAYS = 90  # log từng lần chạy quá hạn sẽ bị xóa khi bắt đầu lần chạy mới


def _now():
    return datetime.now(VN_TZ)


def _run_step(name, cwd, cmd, log):
    """Chạy một bước, đầu ra vào log. Trả về (ok, mã thoát, số giây)."""
    banner = f"\n===== {name} ({_now():%H:%M:%S}) : {' '.join(cmd[1:])}\n"
    log.write(banner)
    log.flush()
    print(banner.strip(), flush=True)
    t0 = time.time()
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUNBUFFERED": "1"}
    proc = subprocess.run(cmd, cwd=cwd, stdout=log, stderr=subprocess.STDOUT, env=env)
    secs = round(time.time() - t0, 1)
    log.write(f"----- {name}: mã thoát {proc.returncode}, {secs} giây\n")
    log.flush()
    print(f"  -> mã thoát {proc.returncode}, {secs} giây", flush=True)
    return proc.returncode == 0, proc.returncode, secs


def _record(entry):
    os.makedirs(LOGS, exist_ok=True)
    p = os.path.join(LOGS, "run_status.json")
    hist = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []
    hist = (hist + [entry])[-60:]  # giữ 60 lần chạy gần nhất
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(hist, f, ensure_ascii=False, indent=1)
    os.replace(tmp, p)


def _prune_logs():
    cutoff = time.time() - KEEP_LOG_DAYS * 86400
    for name in os.listdir(LOGS) if os.path.isdir(LOGS) else []:
        p = os.path.join(LOGS, name)
        if name.startswith("daily_") and name.endswith(".log") and os.path.getmtime(p) < cutoff:
            os.remove(p)


def _done_today():
    """Có lần chạy thành công trong ngày (giờ VN)? Dùng để timer 20:00 chỉ chạy lại khi 18:00 lỗi."""
    p = os.path.join(LOGS, "run_status.json")
    hist = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []
    today = _now().strftime("%Y-%m-%d")
    return any(e.get("ok") and str(e.get("started", "")).startswith(today) for e in hist)


def _status(n=10):
    p = os.path.join(LOGS, "run_status.json")
    hist = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []
    for e in hist[-n:]:
        print(f"{e.get('started')}  ok={e.get('ok')}  lỗi ở: {e.get('failed_step')}  log: {e.get('log')}")
    if not hist:
        print("Chưa có lần chạy nào.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default=None, help="chỉ chạy bước có tên này")
    ap.add_argument("--status", action="store_true", help="in 10 lần chạy gần nhất rồi thoát")
    a = ap.parse_args()
    if a.status:
        return _status()
    _prune_logs()  # khóa chống chạy chồng nằm ở deploy/run_daily.sh (flock); daily.py không khóa lần nữa
    if a.only is None and _done_today():
        print("Hôm nay đã chạy thành công, bỏ qua (lần chạy dự phòng).")
        sys.exit(0)
    steps = [s for s in STEPS if a.only is None or s[0] == a.only]
    if not steps:
        sys.exit(f"Không có bước tên {a.only!r}. Các bước: {[s[0] for s in STEPS]}")
    os.makedirs(LOGS, exist_ok=True)
    stamp = _now()
    log_path = os.path.join(LOGS, f"daily_{stamp:%Y%m%d_%H%M%S}.log")
    entry = {"started": stamp.isoformat(timespec="seconds"), "steps": [], "ok": False, "failed_step": None,
             "warnings": [], "log": os.path.relpath(log_path, ROOT)}
    with open(log_path, "w", encoding="utf-8") as log:
        for name, cwd, cmd, critical in steps:
            ok, rc, secs = _run_step(name, cwd, cmd, log)
            entry["steps"].append({"name": name, "ok": ok, "rc": rc, "seconds": secs})
            if not ok and not critical:
                entry["warnings"].append(name)
                continue
            if not ok:
                entry["failed_step"] = name
                break
    entry["ok"] = entry["failed_step"] is None and len(entry["steps"]) == len(steps)
    entry["finished"] = _now().isoformat(timespec="seconds")
    _record(entry)
    if entry["ok"]:
        warn = f" (cảnh báo, bước không bắt buộc lỗi: {', '.join(entry['warnings'])})" if entry["warnings"] else ""
        print(f"\nXONG: đủ {len(steps)} bước{warn}. Log: {log_path}")
        sys.exit(0)
    print(f"\nLỖI ở bước {entry['failed_step']}. Xem {log_path}")
    sys.exit(1)


if __name__ == "__main__":
    main()
