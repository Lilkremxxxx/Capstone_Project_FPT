"""Plain-text status of today's run, for the Claude check in supervise.sh (Claude has no tools: this is all it sees).

    python status.py
"""
import concurrent.futures as cf
import glob
import hashlib
import json
import os
import shutil
import subprocess
from datetime import datetime

import lib
import predict_gemini as pg

MINI = os.path.expanduser("~/FPT_Capstone/live_benchmark")


def main():
    now = datetime.now()
    print(f"Bây giờ: {now:%A %Y-%m-%d %H:%M}")
    try:
        t = str(lib.prices(20).date.max().date())
    except Exception as e:  # DB down: say so, the check decides
        t = None
        print(f"DB: LỖI {e}")
    print(f"Phiên mới nhất trên DB: {t}")
    rows = lib.ledger()
    sealed = next((r for r in rows if r["session"] == t), None)
    print(f"Đã niêm phong {len(rows)} phiên; phiên {t}: {'ĐÃ niêm phong lúc ' + sealed['sealed_at'] if sealed else 'CHƯA niêm phong'}")
    d = os.path.join(lib.HERE, "predictions", t or "-")
    for f in sorted(glob.glob(f"{d}/*.json")):
        j = json.load(open(f))
        if "predictions" in j:
            print(f"  {os.path.basename(f)}: {len(j['predictions'])}/{j.get('n_expected', 47)} mã"
                  + (f", started_at {j['started_at']}, {j.get('wall_s', '?')} s" if "started_at" in j else ""))
    if sealed:
        ok = []
        for f, h in sealed["files"].items():
            p = os.path.join(MINI, "predictions", t, f)
            ok.append(os.path.exists(p) and hashlib.sha256(open(p, "rb").read()).hexdigest() == h)
        print(f"  sha bản chép ~/FPT_Capstone: {'khớp' if all(ok) else 'KHÔNG KHỚP hoặc thiếu'}")
    raw = os.path.join(d, "gemini_raw.json")
    if os.path.exists(raw):
        r = json.load(open(raw))
        if r.get("error"):
            print(f"Gemini LỖI: {r['error']}")
        print(f"Gemini: tài khoản {r.get('accounts')}, {r.get('per_account')} lượt/tài khoản, hạn chót {r.get('deadline')}")
        for c in r["calls"]:
            print(f"  {c['account']}{' (gọi lại cho ' + c['retry_of'] + ')' if c.get('retry_of') else ''}: "
                  f"{len(c['tickers'])} mã, timed_out={c['timed_out']}, đầu câu trả lời: {c['text'][:120]!r}")
        g = json.load(open(os.path.join(d, "gemini.json")))
        for x in g["predictions"][:3]:
            print(f"--- giải thích mẫu {x['ticker']} ({x['label']}):\n{(x.get('explanation') or '')[:1500]}")
    accs = pg.profiles()
    with cf.ThreadPoolExecutor(len(accs) or 1) as ex:
        us = dict(zip(accs, ex.map(pg.agy.usage, accs)))
    quota_left = {}
    for a, u in us.items():
        if u:
            quota_left[a] = u[0]
        else:
            quota_left[a] = "không đọc được (chưa đăng nhập?)"
    print("Quota tuần còn lại (%):", quota_left)
    loose = [a for a in accs if not pg.web_only(a)]
    if loose:
        print(f"!!! SỰ CỐ: settings.json của {loose} không còn chặn lệnh/đọc/ghi file: predict_gemini bỏ qua các tài khoản này")
    # 10-13/11/2026 four sessions sealed with Gemini 0/47 and the check said "không can thiệp": make it impossible to miss
    gj = os.path.join(d, "gemini.json")
    if os.path.exists(gj):
        gemini_js = json.load(open(gj))
        n_g = len(gemini_js["predictions"])
    else:
        n_g = None
    if not any(us.values()):
        print("!!! SỰ CỐ: không tài khoản agy nào đọc được quota (chưa đăng nhập / agy hỏng): Gemini không thể chạy")
    if t and n_g is not None and n_g == 0:
        print(f"!!! SỰ CỐ: Gemini 0 mã cho phiên {t}: phải báo người dùng ('SỰ CỐ:' trong log_line và đầu report)")
    print(f"Đĩa trống: {shutil.disk_usage(os.path.expanduser('~')).free / 1e9:.1f} GB")
    mine = 0  # only agy started by the benchmark (LB_BENCH=1): the owner's hub uses the same ~/.agy_profiles since 9/11
    for pid in subprocess.run(["pgrep", "-u", str(os.getuid()), "-x", "agy"], capture_output=True, text=True).stdout.split():
        try:
            env_block = b"\0" + open(f"/proc/{pid}/environ", "rb").read()
            mine += b"\0LB_BENCH=1\0" in env_block
        except OSError:
            pass
    print(f"agy của benchmark còn chạy (không tính lượt đọc quota ngay trên): {mine}")
    s = os.path.join(lib.HERE, "scores", "SUMMARY.md")
    if os.path.exists(s):
        print("--- scores/SUMMARY.md (đầu):\n" + open(s).read()[:1500])
    log = os.path.join(lib.HERE, "logs", f"night_{now:%Y-%m-%d}.log")
    if os.path.exists(log):
        print("--- log night.sh hôm nay (cuối):\n" + "".join(open(log).readlines()[-40:]))


if __name__ == "__main__":
    main()
