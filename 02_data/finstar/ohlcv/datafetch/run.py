"""Tải + hợp nhất dữ liệu.

python -m datafetch.run                 # dùng cache có sẵn, chỉ tải mã còn thiếu
python -m datafetch.run --refresh       # xóa cache, tải lại toàn bộ (và làm mới danh sách mã)
python -m datafetch.run --skip-download # chỉ dựng lại file từ cache
"""
import argparse
import os
import shutil
import sys

from pipeline import io as pio

from . import common, reconcile, ssi, vietcap


def _swap_refresh(cfg, dirs, download):
    """--refresh: đổi cache cũ sang <dir>.old, tải vào thư mục mới; thành công thì xóa bản cũ, lỗi thì khôi phục."""
    old = {k: pio.path(cfg, k) + ".old" for k in dirs}
    for k in dirs:
        shutil.rmtree(old[k], ignore_errors=True)
        if os.path.exists(pio.path(cfg, k)):
            os.replace(pio.path(cfg, k), old[k])
    try:
        failed = download()
    except Exception:  # noqa: BLE001
        failed = ["<exception>"]
    if failed:
        for k in dirs:
            shutil.rmtree(pio.path(cfg, k), ignore_errors=True)
            if os.path.exists(old[k]):
                os.replace(old[k], pio.path(cfg, k))
        return failed
    for k in dirs:
        shutil.rmtree(old[k], ignore_errors=True)
    return []


def main():
    pio.utf8_console()
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=None)
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--skip-download", action="store_true")
    a = ap.parse_args()
    cfg = pio.load_config(a.config)
    syms = common.symbols(cfg, refresh=a.refresh)
    tickers = syms["symbol"].tolist()
    start, end = common.date_range(cfg)
    print(f"{len(tickers)} mã, {start} -> {end}")
    if not a.skip_download:
        def download():
            return vietcap.download(cfg, tickers) + ssi.download(cfg, tickers)
        if a.refresh:
            failed = _swap_refresh(cfg, ("raw_vietcap", "raw_ssi"), download)
        else:
            failed = download()
        if failed:
            print("Mã lỗi (chạy lại để thử tiếp):", sorted(set(failed)))
            sys.exit(1)
    vietcap.build(cfg, syms)
    out = reconcile.run(cfg, tickers)
    print(f"-> {out}")


if __name__ == "__main__":
    main()
