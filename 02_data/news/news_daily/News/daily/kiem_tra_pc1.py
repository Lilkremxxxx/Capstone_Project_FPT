"""Kiểm tra PC1 sẵn sàng chạy pipeline tin: python kiem_tra_pc1.py (không gọi LLM). Mã thoát 0 = tất cả đạt."""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
failed = []


def check(name, fn):
    try:
        print(f"ĐẠT  {name}: {fn()}", flush=True)
    except BaseException as e:  # keep going: the point is the full list of what is missing
        failed.append(name)
        print(f"LỖI  {name}: {type(e).__name__}: {str(e)[:200]}", flush=True)


def modules():
    import legacy
    import run_daily  # noqa: F401
    import stage_b  # noqa: F401
    legacy.v1_crawlers(), legacy.v1_cleaners(), legacy.v2_phase1(), legacy.v2_phase2(), legacy.v2_adjudication()
    return "đủ code v1, v2"


def lock():
    import portable_lock as L
    p = Path(tempfile.mkdtemp()) / "x.lock"
    fh = open(p, "a")
    L.lock(fh, block=False)
    code = f"import sys; sys.path.insert(0, {str(HERE)!r}); import portable_lock as L\nfh = open({str(p)!r}, 'a')\n" \
           "try:\n    L.lock(fh, block=False); print('got')\nexcept BlockingIOError:\n    print('busy')"
    busy = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True).stdout.strip()
    L.unlock(fh)
    free = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True).stdout.strip()
    assert (busy, free) == ("busy", "got"), (busy, free)
    return "chặn được tiến trình thứ hai"


def database():
    import run_daily
    import stage_a
    assert run_daily.load_pg_env(stage_a.STATE_DIR / "pg.env"), "thiếu state/pg.env"
    n = stage_a.pg_query_text("select count(*) from news.news_articles_live")
    return f"{n.strip()} bài trong news_articles_live"


def minipc():
    r = subprocess.run(["ssh", "-o", "BatchMode=yes", "minipc", "wc -c FPT_Capstone/news_daily_pc1/News/daily/state/stage.parquet"],
                       capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr[:200]
    return r.stdout.split()[0] + " byte stage.parquet"


def timezone():
    import pandas as pd
    return pd.Timestamp("2026-11-02 14:15", tz="Asia/Ho_Chi_Minh").tz_convert("UTC")


def models():
    import torch
    import v2_steps as S
    device = "cuda" if torch.cuda.is_available() else "cpu"
    m = S.Models(device)
    return f"{device}, {m.__class__.__name__} sẵn sàng"


def state():
    s = HERE / "state"
    missing = [f for f in ("stage.parquet", "live_articles.parquet", "history_cache_v2_4_emb.npz") if not (s / f).exists()]
    assert not missing, missing
    return "có đủ"


for name, fn in [("Code", modules), ("Dữ liệu trạng thái", state), ("Khoá file", lock), ("Múi giờ", timezone), ("DB", database),
                 ("Minipc", minipc), ("Model", models)]:
    check(name, fn)
print("\nKẾT QUẢ:", "tất cả đạt" if not failed else "còn lỗi: " + ", ".join(failed))
sys.exit(1 if failed else 0)
