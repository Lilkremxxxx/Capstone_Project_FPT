"""Tải tăng dần Vietcap + SSI, lưu snapshot gốc, phát hiện nhà cung cấp sửa lịch sử.

python -m datafetch.incremental [--sessions 20] [--tickers FPT,VCB] [--apply-revisions]

Mỗi lần chạy, với từng mã (đã có cache đầy đủ trong data/raw/{vietcap,ssi}):
  1. Gọi API cho N phiên gần nhất đến phiên đã chốt (xem fetch.session_cutoff_hour), ở cả hai nguồn.
  2. Lưu phản hồi gốc Vietcap (JSON) vào data/snapshots/vietcap/<ngày chạy>/<mã>.json kèm sha256 trong MANIFEST.jsonl.
  3. So các phiên chồng lấn với cache: trường số đổi giá trị -> ghi data/revisions.jsonl (kèm nguồn).
     Phiên mới -> nối vào cache. Không ghi đè giá trị cũ (trừ khi --apply-revisions).
  4. Trường giá điều chỉnh (…Adjusted) đổi: đây là sự kiện quyền (cổ tức, chia tách) làm đổi cả lịch sử,
     không phải nhà cung cấp sửa số. Khi đó tải lại toàn bộ lịch sử mã đó thay vì nối thêm.
Gặp HTTP 403/429: dừng ngay (không thử lại), ghi data/snapshots/_blocked.json; chạy lại chỉ khi qua cooldown.
Mã lỗi mạng, không có phiên, hoặc chưa có cache: bỏ qua mã đó; cuối cùng thoát với mã 2 nếu còn mã chưa cập nhật.
Ngày kết thúc là phiên đã chốt gần nhất (giờ VN, xem fetch.session_cutoff_hour).
"""
import argparse
import hashlib
import json
import os
import sys
import time
from datetime import date, datetime, timedelta, timezone

import numpy as np
import pandas as pd
import requests

from pipeline import io as pio

from . import common, ssi, vietcap

ADJ_TAG = "Adjusted"  # trường giá điều chỉnh sự kiện quyền (openPriceAdjusted, closePriceAdjusted, ...)
VIETCAP_OUT = "%Y-%m-%dT00:00:00"  # định dạng ngày đang có trong cache Vietcap
SSI_OUT = "%d/%m/%Y"  # định dạng ngày trong cache SSI (reconcile đọc đúng định dạng này)


def _snap_dir(cfg):
    return os.path.join(os.path.dirname(os.path.dirname(pio.path(cfg, "raw_vietcap"))), "snapshots")


def _blocked_ok(cfg, sd):
    p = os.path.join(sd, "_blocked.json")
    if not os.path.exists(p):
        return True, ""
    cool = cfg["fetch"]["incremental"]["cooldown_hours"]
    st = json.load(open(p, encoding="utf-8"))
    hrs = (datetime.now(timezone.utc) - datetime.fromisoformat(st["at"])).total_seconds() / 3600
    return hrs >= cool, f"bị chặn {st['at']} ({hrs:.1f} giờ trước, cần ≥ {cool})"


def merge_recent(cp, new, src, parse_fmt, out_fmt, sym, today, rev_path, apply_revisions):
    """Hợp các phiên mới tải vào cache CSV. Trả về (n_phiên_mới, n_ô_sửa) hoặc None nếu trường điều chỉnh đổi
    (khi đó cache không bị ghi; người gọi phải tải lại toàn bộ)."""
    old = pd.read_csv(cp)
    old = old.assign(_key=pd.to_datetime(old["tradingDate"], format=parse_fmt).dt.normalize())
    new = new.assign(_key=pd.to_datetime(new["tradingDate"], format=parse_fmt).dt.normalize())
    both = old.merge(new, on="_key", suffixes=("_old", "_new"))
    num = [c for c in old.columns if c not in ("tradingDate", "_key") and f"{c}_new" in both
           and pd.api.types.is_numeric_dtype(old[c])]
    revs = []
    for c in num:
        a, b = both[f"{c}_old"].astype(float), both[f"{c}_new"].astype(float)
        diff = a.notna() & b.notna() & ((a - b).abs() > 1e-9 * np.maximum(1.0, a.abs()))
        if not diff.any():
            continue
        if ADJ_TAG in c:
            return None
        for _, r in both.loc[diff].iterrows():
            revs.append({"source": src, "symbol": sym, "date": r["_key"].strftime("%Y-%m-%d"), "field": c,
                         "old": float(r[f"{c}_old"]), "new": float(r[f"{c}_new"]),
                         "detected_at": today.isoformat()})
    if revs:
        with open(rev_path, "a", encoding="utf-8") as f:
            for r in revs:
                f.write(json.dumps(r) + "\n")
    # Nguồn có thể công bố muộn một phần (SSI 18:00 02/11/2026: DCM chưa có khối ngoại): lấp ô trống của phiên mới nhất.
    # Ô đã có số vẫn theo luật revision ở trên; phiên cũ giữ nguyên để không đổi dữ liệu quá khứ khi benchmark đang chạy.
    fresh = new[new["_key"] == new["_key"].max()].drop_duplicates("_key").set_index("_key")
    filled = 0
    for c in num:
        vals = old.loc[old[c].isna(), "_key"].map(fresh[c]).astype(float).dropna()
        old.loc[vals.index, c] = vals
        filled += len(vals)
    if filled:
        print(f"[{sym}] {src}: lấp {filled} ô trống", flush=True)
    added = new[~new["_key"].isin(old["_key"])].copy()
    added["tradingDate"] = added["_key"].dt.strftime(out_fmt)
    if apply_revisions and revs:
        base = old[~old["_key"].isin(new["_key"])]
        replaced = new.assign(tradingDate=new["_key"].dt.strftime(out_fmt))
        merged = pd.concat([base, replaced], ignore_index=True)
    elif len(added) or filled:
        merged = pd.concat([old, added], ignore_index=True) if len(added) else old
    else:
        return 0, len(revs)
    merged = merged.sort_values("_key").drop(columns="_key")
    common.write_atomic(cp, lambda tmp: merged.to_csv(tmp, index=False))
    return len(added), len(revs)


def _refetch_full(cfg, sym, src, sess):
    """Tải lại toàn bộ lịch sử một mã (sau khi giá điều chỉnh đổi). Ghi nguyên tử: lỗi giữa chừng giữ cache cũ."""
    start, end = common.date_range(cfg)
    if src == "vietcap":
        rows, _ = vietcap.fetch_range(sess, cfg, sym, start, end)
        p = os.path.join(pio.path(cfg, "raw_vietcap"), f"{sym}.csv")
        common.write_atomic(p, lambda tmp: pd.DataFrame(rows).to_csv(tmp, index=False))
        return len(rows)
    df = ssi.fetch_range(sess, cfg, sym, start, end)
    p = os.path.join(pio.path(cfg, "raw_ssi"), f"{sym}.csv")
    common.write_atomic(p, lambda tmp: df.to_csv(tmp, index=False))
    return len(df)


def run(cfg, tickers, sessions, apply_revisions):
    sd = _snap_dir(cfg)
    os.makedirs(sd, exist_ok=True)
    ok, why = _blocked_ok(cfg, sd)
    if not ok:
        sys.exit(f"Đang cooldown: {why}")
    today = date.today()  # ngày chạy, dùng đặt tên thư mục snapshot
    end = common.last_completed_session(cfg)  # chỉ lấy đến phiên đã chốt
    start = end - timedelta(days=int(sessions * 1.6) + 5)  # đủ N phiên kể cả cuối tuần/lễ
    interval = cfg["fetch"]["incremental"]["min_interval_sec"]
    sess_v, sess_s = common.session(cfg, "vietcap"), common.session(cfg, "ssi")
    day_dir = os.path.join(sd, "vietcap", today.isoformat())
    os.makedirs(day_dir, exist_ok=True)
    rev_path = os.path.join(os.path.dirname(sd), "revisions.jsonl")
    n_new = n_rev = 0
    done = set()  # mã đã cập nhật xong; mọi mã còn lại được coi là CHƯA cập nhật
    for sym in tickers:
        vp = os.path.join(pio.path(cfg, "raw_vietcap"), f"{sym}.csv")
        sp = os.path.join(pio.path(cfg, "raw_ssi"), f"{sym}.csv")
        if not (os.path.exists(vp) and os.path.exists(sp)):
            # mã mới (hoặc cache mất): tải đủ lịch sử hai nguồn, không tạo cache cắt cụt
            print(f"[{sym}] thiếu cache, tải đủ lịch sử", flush=True)
            try:
                for src, sess in (("vietcap", sess_v), ("ssi", sess_s)):
                    n = _refetch_full(cfg, sym, src, sess)
                    print(f"[{sym}] {src}: {n} phiên (tải đủ)", flush=True)
                done.add(sym)
            except PermissionError as e:
                json.dump({"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "error": str(e)},
                          open(os.path.join(sd, "_blocked.json"), "w", encoding="utf-8"))
                print(f"DỪNG: {e}. Chạy lại sau {cfg['fetch']['incremental']['cooldown_hours']} giờ.")
                break
            except (requests.RequestException, RuntimeError, ValueError) as e:
                print(f"[{sym}] lỗi tải đủ lịch sử, bỏ qua: {e!r}")
            continue
        try:
            time.sleep(interval)
            v_rows, v_raws = vietcap.fetch_range(sess_v, cfg, sym, start, end)
            time.sleep(interval)
            s_new = ssi.fetch_range(sess_s, cfg, sym, start, end)
        except PermissionError as e:
            json.dump({"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "error": str(e)},
                      open(os.path.join(sd, "_blocked.json"), "w", encoding="utf-8"))
            print(f"DỪNG: {e}. Chạy lại sau {cfg['fetch']['incremental']['cooldown_hours']} giờ.")
            break
        except (requests.RequestException, RuntimeError, ValueError) as e:
            print(f"[{sym}] lỗi tải, bỏ qua: {e!r}")
            continue
        if not v_rows:
            print(f"[{sym}] Vietcap không trả phiên nào")
            continue
        body = b"\n".join(v_raws)
        with open(os.path.join(day_dir, f"{sym}.json"), "wb") as f:
            f.write(body)
        with open(os.path.join(sd, "MANIFEST.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps({"symbol": sym, "file": f"vietcap/{today.isoformat()}/{sym}.json",
                                "sha256": hashlib.sha256(body).hexdigest(), "n_rows": len(v_rows),
                                "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}) + "\n")
        msg = []
        for src, cp, new, pf, of in (
                ("vietcap", vp, pd.DataFrame(v_rows), "mixed", VIETCAP_OUT),
                ("ssi", sp, s_new, SSI_OUT, SSI_OUT)):
            if new.empty:
                continue
            res = merge_recent(cp, new, src, pf, of, sym, today, rev_path, apply_revisions)
            if res is None:
                n = _refetch_full(cfg, sym, src, sess_v if src == "vietcap" else sess_s)
                msg.append(f"{src}: giá điều chỉnh đổi, tải lại {n} phiên")
            else:
                added, revd = res
                n_new += added
                n_rev += revd
                msg.append(f"{src} +{added}" + (f", {revd} ô sửa" if revd else ""))
        done.add(sym)
        print(f"[{sym}] " + " | ".join(msg), flush=True)
    print(f"Xong: {n_new} phiên mới, {n_rev} ô bị nhà cung cấp sửa (xem {rev_path}), đến phiên {end}")
    failed = [s for s in tickers if s not in done]
    if failed:
        # mã lỗi phải làm job thất bại, không được coi như "không có phiên mới" (reconcile sẽ hiểu nhầm là tạm ngừng)
        print(f"CHƯA CẬP NHẬT {len(failed)} mã: {', '.join(failed)}")
        sys.exit(2)


def main():
    pio.utf8_console()
    ap = argparse.ArgumentParser()
    ap.add_argument("--sessions", type=int, default=20)
    ap.add_argument("--tickers", default=None)
    ap.add_argument("--apply-revisions", action="store_true",
                    help="ghi đè cache bằng giá trị mới của các phiên chồng lấn")
    ap.add_argument("--config", default=None)
    a = ap.parse_args()
    cfg = pio.load_config(a.config)
    tickers = a.tickers.split(",") if a.tickers else cfg["fetch"]["tickers"]
    run(cfg, tickers, a.sessions, a.apply_revisions)


if __name__ == "__main__":
    main()
