"""FinSTAR demo cho hội đồng: xem dữ liệu mẫu và chạy thử từng bước như trong luận văn. Không cần database, minipc hay GPU.

  python demo.py                 chạy tất cả bên dưới theo thứ tự
  python demo.py data --row 5    §3: một dòng của bảng train (nhãn, cửa sổ giá, 7 module dữ kiện, fact sheet, lời giải thích)
  python demo.py check --tamper  §4.3: bộ kiểm C1–C7 trên lời giải thích; --tamper chèn một con số bịa để thấy C3 bắt lỗi
  python demo.py tokens          §4.2: 11 token số của Transformer đa nhiệm (trọng số chưa train, chỉ xem kích thước)
  python demo.py predict         §4.4: LightGBM tính lại 47 mã của phiên 30/10/2026, đối chiếu file đã niêm phong
  python demo.py explain --ticker FPT   lời giải thích đã niêm phong của một mã
  python demo.py score           §5.5: bảng điểm live benchmark (bản 26/11/2026, 19 phiên)

Dữ liệu mẫu: sample_data/ (240 dòng train/val, không có dòng test). Mở sample_train_val.csv bằng Excel để xem nhanh.
"""
import argparse
import importlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SAMPLE = HERE / "sample_data" / "sample_train_val.parquet"
SCORES = HERE / "sample_data" / "live_scores_20261126"
CHECKER = ROOT / "02_data/ground_truth/ground_truth_verify/Data_GroundTruth_v7_bang/scripts"  # bộ kiểm C1–C7 mà eval_head2.py dùng
LABEL_VI = {-1: "ĐI NGANG (FLAT)", 0: "KÉM thị trường (DOWN)", 1: "VƯỢT thị trường (UP)"}
MODULES = {"gt_ohlcv_vi": "Giá", "gt_market_vi": "Thị trường", "gt_news_vi": "Tin tức", "gt_bctc_vi": "BCTC",
           "gt_sector_vi": "Ngành", "gt_esg_vi": "ESG", "gt_memory_vi": "Sự kiện cũ"}


def title(t):
    print(f"\n{'=' * 8} {t} {'=' * 8}", flush=True)  # flush: main.py chạy ở tiến trình con, in xen vào


def load():
    d = pd.read_parquet(SAMPLE)
    assert d["split"].isin(["train", "val"]).all(), "mẫu chỉ được có train/val"
    return d


def data(a):
    d = load()
    title("§3 Dữ liệu: mẫu 240 dòng của bảng train (79.676 dòng, 127 cột)")
    print(pd.crosstab(d["split"], d["label_direction"].map(LABEL_VI)).to_string())
    r = d.iloc[a.row]
    w = np.stack(r["ohlcv_window"])
    print(f"\nDòng {a.row}: {r['ticker']}, phiên {pd.Timestamp(r['date']):%d/%m/%Y}, tập {r['split']}")
    print(f"Nhãn: {LABEL_VI[int(r['label_direction'])]}, lợi suất vượt thị trường 5 phiên = {r['excess_return_5d']:+.2f} điểm %")
    print(f"Cửa sổ giá đưa vào model: {w.shape[0]} phiên x {w.shape[1]} giá trị (đã chuẩn hoá); 3 phiên cuối:\n{np.round(w[-3:], 3)}")
    print("\n7 module dữ kiện (code tạo, không dùng LLM, không nhìn nhãn):")
    for col, name in MODULES.items():
        n = r[col.replace("gt_", "n_facts_").replace("_vi", "")]
        print(f"  {name:10} {int(n)} dữ kiện")
    print(f"Bộ chọn giữ {int(r['n_selected'])} dữ kiện -> fact sheet ({int(r['n_tokens_fact_sheet'])} token):\n")
    print(r["fact_sheet_vi"])
    print(f"\nLời giải thích tham chiếu (Gemini viết, đã qua C1–C7):\n\n{r['explanation_vi']}")


def check(a):
    sys.path.insert(0, str(CHECKER))
    audit = importlib.import_module("12_l2_audit")
    tickers = json.loads((ROOT / "Stock_universe.json").read_text(encoding="utf-8"))["symbols_list"]
    d = load()

    def run(r, text):
        res = audit.audit_one(text, r["fact_sheet_vi"], int(r["label_direction"]), r["ticker"],
                              f"{pd.Timestamp(r['date']):%d/%m/%Y}", tickers, r["kich_ban"])
        return audit.audit_honesty(res, text, bool(r["nguoc_kich_ban"]))

    title("§4.3 Bộ kiểm C1–C7")
    ok = [run(r, r["explanation_vi"])["ok"] for _, r in d.iterrows()]
    print(f"Mẫu: {sum(ok)}/{len(ok)} lời giải thích tham chiếu qua C1–C7. Mẫu chỉ lấy bài đã qua kiểm (head2_mask), nên 100% là do cách lấy mẫu,")
    print("không phải kết quả của model (model trên test: 97,4%, §5.3). Dùng --tamper để thấy bộ kiểm bắt lỗi.")
    r = d.iloc[a.row]
    text = r["explanation_vi"]
    if a.tamper:  # chèn một con số không có trong fact sheet
        text = text.replace("Kết luận:", "Doanh thu dự kiến đạt 98.765 tỷ. Kết luận:", 1)
        print("(--tamper: đã chèn câu 'Doanh thu dự kiến đạt 98.765 tỷ.' vào trước phần Kết luận)")
    res = run(r, text)
    names = {"C1_structure": "C1 đủ 5 phần, đúng thứ tự", "C2_header": "C2 tiêu đề đúng nhãn",
             "C3_numbers": "C3 mọi con số có trong fact sheet", "C4_tickers": "C4 không nhắc mã lạ",
             "C5_wording": "C5 không dùng từ cấm", "C6_length": "C6 độ dài 100–280 từ",
             "C7_honesty": "C7 thừa nhận khi dữ kiện ngược kịch bản"}
    print(f"\nDòng {a.row} ({r['ticker']}):")
    for k, v in names.items():
        extra = {"C3_numbers": res.get("extra_numbers"), "C6_length": f"{res['n_words']} từ"}.get(k)
        print(f"  {'ĐẠT ' if res[k] else 'TRƯỢT'}  {v}" + (f"  [{extra}]" if extra else ""))
    print(f"Kết quả: {'qua' if res['ok'] else 'không qua'}. Lưu ý: bộ kiểm đo hình thức và việc chép số, không đo lập luận đúng sai.")


def tokens(a):
    try:
        import torch
    except ImportError:
        print("\ntokens: cần torch (pip install torch), bỏ qua bước này")
        return
    sys.path.insert(0, str(ROOT / "03_model"))
    from t1.model_t1 import GROUPS, NumEncoder
    title("§4.2 Biến số thành 11 token số (trọng số chưa train: chỉ xem kích thước)")
    r = load().iloc[a.row]
    hidden = 1536  # kích thước vector chữ của Qwen2.5-1.5B
    enc = NumEncoder(hidden, emb_std=0.02).eval()
    b = {"ohlcv": torch.tensor(np.stack(r["ohlcv_window"]), dtype=torch.float32)[None], "ids": torch.zeros(1, 2, dtype=torch.long)}
    for g, w in GROUPS.items():  # giá trị nhóm để 0, mask 0 (= thiếu): chỉ để chạy được, không phải dữ liệu thật
        b[g], b[f"{g}_mask"] = torch.zeros(1, w), torch.zeros(1, w)
    with torch.no_grad():
        out = enc(b)
    print(f"Cửa sổ giá {tuple(b['ohlcv'].shape[1:])} -> 6 mẩu x 50 số -> 6 token")
    for g, w in GROUPS.items():
        print(f"Nhóm {g:5} {w:2} chỉ báo + {w} mask -> 1 token")
    print("Mã cổ phiếu + ngành (bảng tra) -> 1 token")
    print(f"Kết quả: {tuple(out.shape)} = 1 mẫu x {out.shape[1]} token x {out.shape[2]} chiều (cùng cỡ vector chữ của Qwen)")
    print("Các token này được nối vào trước fact sheet; đầu dự báo đọc vector tại special token sau fact sheet.")


def via_main(cmd, *extra):
    subprocess.run([sys.executable, str(ROOT / "main.py"), cmd, *extra], cwd=ROOT, check=True)


def predict(a):
    title("§4.4 LightGBM (Approach 2) tính lại một phiên live")
    via_main("predict", "--session", a.session)


def explain(a):
    title("Lời giải thích đã niêm phong (bộ giải thích chỉ đọc chữ)")
    via_main("explain", "--session", a.session, "--ticker", a.ticker)


def score(a):
    title("§5.5 Live benchmark: điểm cộng dồn (bản 26/11/2026)")
    pd.set_option("display.width", 160, "display.max_columns", 20)
    print(pd.read_csv(SCORES / "cumulative.csv").round(3).to_string(index=False))
    print("\nChênh lệch ghép cặp (KTC 95%):")
    print(pd.read_csv(SCORES / "paired.csv").round(3).to_string(index=False))
    print("\nDưới 40 phiên nên chỉ mô tả, chưa kết luận. Luận văn chốt 13 phiên; bản này 19 phiên. Chi tiết: sample_data/live_scores_20261126/SUMMARY.md")


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # console Windows mặc định không in được tiếng Việt
    cmds = {"data": data, "check": check, "tokens": tokens, "predict": predict, "explain": explain, "score": score}
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", nargs="?", default="all", choices=["all", *cmds])
    ap.add_argument("--row", type=int, default=0, help="dòng mẫu (0–239)")
    ap.add_argument("--tamper", action="store_true", help="check: chèn một con số bịa")
    ap.add_argument("--session", default="2026-10-30")
    ap.add_argument("--ticker", default="FPT")
    a = ap.parse_args()
    for name in (cmds if a.command == "all" else [a.command]):
        cmds[name](a)


if __name__ == "__main__":
    main()
