"""FinSTAR: chạy lại model trên máy bất kỳ bằng một lệnh. Không cần database, minipc hay GPU (trừ --generate).

  python main.py                                chạy tất cả cho phiên 30/10: check, predict, explain, score
  python main.py predict --session 2026-10-29   head 1 tính lại 47 mã rồi đối chiếu với file đã niêm phong
  python main.py explain --ticker FPT           đọc lời giải thích đã niêm phong của một mã
  python main.py explain --generate             head 2 sinh lại lời giải thích (cần GPU, xem README)
  python main.py score                          điểm benchmark Agent vs FinSTAR
  python main.py test                           chạy bộ test của model
  python main.py data                           các bước xử lý dữ liệu; thêm --run <bước> để chạy một bước
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODEL = ROOT / "model"
LIVE = MODEL / "live"
DEMO = MODEL / "demo"
SEALED = MODEL / "live_benchmark/predictions"
SCORES = MODEL / "live_benchmark/scores"
OUT = ROOT / "outputs"
LORA_SHA = "0b257e72116c2688d8f652f0faf791bf7d6f07618ff1bdea5e79f5a0a9a86c9c"  # PROTOCOL §8, 28/10
LABEL_VI = {"UP": "MẠNH HƠN thị trường", "DOWN": "YẾU HƠN thị trường", "FLAT": "NGANG thị trường"}
FIRST_FIXED_SESSION = "2026-10-27"  # 22, 23, 26/10 niêm phong với tên lớp sai (PROTOCOL §8): FLAT ở đó là DOWN của model

# (tên, thư mục, lệnh, cần gì). Các bước này đọc nguồn thật nên cần .env và PostgreSQL, xem docs/ và README.md.
DATA_STEPS = [
    ("ohlcv", "data_pipeline/finstar", [sys.executable, "daily.py"], "PostgreSQL, finstar/.env"),
    ("news", "data_pipeline/Script_auto_crawl", ["bash", "run.sh", "news"], "Linux, PostgreSQL"),
    ("bctc", "data_pipeline/Script_auto_crawl", ["bash", "run.sh", "bctc"], "Linux, PostgreSQL"),
    ("bctn", "data_pipeline/Script_auto_crawl", ["bash", "run.sh", "bctn"], "Linux, PostgreSQL"),
    ("facts", "data_pipeline/ground_truth/h2_facts", ["bash", "build_day.sh"], "Linux, PostgreSQL; thêm ngày YYYY-MM-DD"),
]


def run(cmd, cwd=ROOT):
    print("$", " ".join(str(c) for c in cmd))
    subprocess.run([str(c) for c in cmd], cwd=cwd, check=True)


def check(_):
    assert sys.version_info >= (3, 10), "cần Python 3.10 trở lên"
    missing = []
    for m in ("lightgbm", "numpy", "pandas", "pyarrow"):
        try:
            __import__(m)
        except ImportError:
            missing.append(m)
    assert not missing, f"thiếu {missing}: chạy pip install -r requirements.txt"
    assert hashlib.sha256((MODEL / "weights/q15b_ck1872/lora/adapter_model.safetensors").read_bytes()).hexdigest() == LORA_SHA, "LoRA khác bản đã niêm phong"
    assert (DEMO / "live_feats.parquet").exists() and SEALED.exists(), "thiếu dữ liệu mẫu"
    print("check: đủ thư viện, LoRA đúng sha256, có dữ liệu mẫu")


def predict(a):
    print("[MODE] actual model inference: LightGBM MHQc_live (CPU) on the derived-feature fixture model/demo/live_feats.parquet, "
          "ranked within the 47-stock live universe, then compared with the sealed forecast")
    OUT.mkdir(exist_ok=True)
    run([sys.executable, LIVE / "predict_live.py", "--feats", DEMO / "live_feats.parquet", "--universe", LIVE / "lb_universe.json",
         "--out", OUT, "--sessions", a.session], cwd=LIVE)
    new_text = (OUT / a.session / "team.json").read_text(encoding="utf-8")
    new = json.loads(new_text)["predictions"]

    sealed_text = (SEALED / a.session / "team.json").read_text(encoding="utf-8")
    sealed_predictions = json.loads(sealed_text)["predictions"]
    old = {}
    for p in sealed_predictions:
        old[p["ticker"]] = p

    universe_text = (LIVE / "lb_universe.json").read_text(encoding="utf-8")
    universe_tickers = json.loads(universe_text)["tickers"]
    universe = set(universe_tickers) - {"ITA"}
    assert {p["ticker"] for p in new} == set(old) == universe and len(new) == len(universe), "danh sách mã khác universe hoặc file niêm phong"
    fixed = a.session >= FIRST_FIXED_SESSION
    sealed_name = {"UP": "UP", "DOWN": "DOWN", "FLAT": "FLAT"} if fixed else {"UP": "UP", "DOWN": "FLAT", "FLAT": "DOWN"}  # PROTOCOL §8
    off = []  # tickers whose label or any of the 3 probabilities differs from the sealed file
    for p in new:
        sealed = old[p["ticker"]]
        if sealed_name[p["label"]] != sealed["label"]:
            off.append(p["ticker"])
            continue
        for c in sealed_name:
            our_prob = p["p_" + c.lower()]
            sealed_prob = sealed["p_" + sealed_name[c].lower()]
            if abs(our_prob - sealed_prob) > 1e-3:
                off.append(p["ticker"])
                break
    assert not off, f"khác file niêm phong: {off}"
    print(f"predict: {len(new)}/{len(universe)} mã khớp file niêm phong {a.session}, cả nhãn lẫn 3 xác suất"
          + ("" if fixed else " (phiên niêm phong với tên lớp FLAT/DOWN đảo, đọc theo PROTOCOL §8)"))
    new.sort(key=lambda p: p["score"], reverse=True)
    for title, rows in (("Mạnh nhất", new[:5]), ("Yếu nhất", new[-5:])):
        print(title + ":", ", ".join(f"{p['ticker']} ({LABEL_VI[p['label']]}, {p['p_up']:.0%})" for p in rows))


def explain(a):
    print("[MODE] " + ("new generation with the released explainer LoRA (GPU)" if a.generate else
          "cached historical replay: the sealed explanation is printed, nothing is generated"))
    if a.generate:
        import torch
        assert torch.cuda.is_available(), "--generate cần GPU CUDA, khoảng 8 GB trở lên"
        if not (OUT / a.session / "team.json").exists():
            predict(a)
        run([sys.executable, LIVE / "gen_live_h2.py", "--facts", DEMO / "fact_sheets.parquet", "--preds", OUT, "--out", OUT / "explanations",
             "--sessions", a.session], cwd=LIVE)
        path = OUT / a.session / "team_with_expl.json"
    else:
        path = SEALED / a.session / "team.json"
    predictions = json.loads(path.read_text(encoding="utf-8"))["predictions"]
    rows = {}
    for p in predictions:
        rows[p["ticker"]] = p
    assert a.ticker in rows, f"không có mã {a.ticker}"
    print(f"\n{a.ticker}, phiên {a.session} ({path.relative_to(ROOT)}):")
    print(rows[a.ticker]["explanation"] or "Phiên này chưa có lời giải thích (28, 29/10 chạy trễ, chỉ để tham khảo).")


def score(a):
    print("[MODE] frozen score snapshot model/live_benchmark/scores (as of 2026-11-26, 19 scored sessions); "
          "the thesis Table 5.7 uses the 13-session snapshot in results/table_5_7_live_benchmark")
    import pandas as pd
    pd.set_option("display.width", 140, "display.max_columns", 20)
    print("\nĐiểm cộng dồn (mốc so sánh cần đủ 40 phiên, hiện mới là số sớm):")
    print(pd.read_csv(SCORES / "cumulative.csv").round(3).to_string(index=False))
    day = pd.read_csv(SCORES / "per_session.csv")
    day = day[day["session"].astype(str) == a.session]
    print(day.round(3).to_string(index=False) if len(day) else f"\nPhiên {a.session} chưa đủ 5 phiên để chấm.")


def test(_):
    try:
        import torch  # noqa: F401
        skip = []
    except ImportError:
        print("chưa cài torch: bỏ qua test head 2 và T1 (requirements-head2.txt)")
        skip = ["--ignore=tests/test_h2.py", "--ignore=tests/test_t1_model.py"]
    run([sys.executable, "-m", "pytest", "tests", "-q", *skip], cwd=MODEL)


def data(a):
    if not a.run:
        print("Thứ tự đầy đủ: README.md (mục Dữ liệu) và docs/. Các bước chạy được từ đây:")
        for name, cwd, cmd, need in DATA_STEPS:
            print(f"  {name:6} {cwd}: {' '.join(Path(c).name for c in cmd)}  (cần {need})")
        return
    step = next((s for s in DATA_STEPS if s[0] == a.run), None)
    assert step, f"không có bước {a.run}"
    run(step[2] + a.extra, cwd=ROOT / step[1])


def everything(a):
    for f in (check, predict, explain, score):
        print(f"\n=== {f.__name__} ===")
        f(a)


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # console Windows mặc định không in được tiếng Việt
    os.environ.update(PYTHONUTF8="1", UNSLOTH_CE_LOSS_TARGET_GB="2")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", nargs="?", default="all", choices=["all", "check", "predict", "explain", "score", "test", "data"])
    ap.add_argument("--session", default="2026-10-30")
    ap.add_argument("--ticker", default="FPT")
    ap.add_argument("--generate", action="store_true", help="head 2 sinh lại thay vì đọc file niêm phong")
    ap.add_argument("--run", help="tên bước dữ liệu")
    a, a.extra = ap.parse_known_args()
    {"all": everything, "check": check, "predict": predict, "explain": explain, "score": score, "test": test, "data": data}[a.command](a)


if __name__ == "__main__":
    main()
