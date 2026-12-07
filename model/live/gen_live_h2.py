"""b2: lời giải thích head 2 (LoRA q15b_ck1872, từ phiên 28/10; trước đó q15b_ck800) cho phiên live, rồi chấm C1–C7 + bộ kiểm chứng E3. Chạy trên PC1 (GPU).

  python gen_live_h2.py --facts live_fact_sheets.parquet --sessions 2026-10-22 2026-10-23 2026-10-26

- Fact sheet: minipc h2_facts (build_day.sh), cần cột selected_facts_json (cờ ngược kịch bản của C7).
- Kịch bản = nhãn MHQc_live trong team_predictions/<ngày>/team.json. Sinh greedy như train_h2.generate, lô 8 trong từng phiên.
- Không sửa team.json. Ghi explanations/<ngày>.parquet + team_predictions/<ngày>/team_with_expl.json: lời giải thích bị
  bộ kiểm chứng loại (C2/C3/C4 trượt) thay bằng câu từ chối, như eval_head2.verify. Chỉ đưa vào benchmark khi
  PROTOCOL §8 đã ghi pipeline này.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path

import pandas as pd
import torch

HERE = Path(__file__).resolve().parent
TM = HERE.parent
sys.path[:0] = [str(TM), str(TM / "h2"), str(TM / "t1")]
import train_h2 as H  # noqa: E402  (trước eval_head2: Unsloth phải được import trước transformers)
from finstar_train import text  # noqa: E402

RUN = TM / "weights/q15b_ck1872"  # q15b chạy hết 1 epoch, chọn theo inner (T-036); ck800 dùng cho phiên 22–27/10
LORA_SHA = "0b257e72116c2688d8f652f0faf791bf7d6f07618ff1bdea5e79f5a0a9a86c9c"  # PROTOCOL §8, 28/10
CLS = {"FLAT": 0, "DOWN": 1, "UP": 2}  # thứ tự lớp của data.LABEL_MAP / TITLE
GEN_BS = 8  # như lúc chấm val (98%); sinh theo phiên nên lô cố định: chạy lại cho y hệt chữ (3 lần, 26/10). Lô 1 cũng lặp lại được nhưng trượt C3 7/141 (lô 8: 0/141)
TITLE_REL = {"TĂNG GIÁ": "MẠNH HƠN THỊ TRƯỜNG", "GIẢM GIÁ": "YẾU HƠN THỊ TRƯỜNG", "ĐI NGANG": "NGANG THỊ TRƯỜNG"}
KB_REL = re.compile(r"(kịch bản) (tăng giá|giảm giá|đi ngang)(?: (?:vượt trội so với|vượt|so với|kém) thị trường)?", re.I)


def market_wording(t):
    """Nhãn là so với trung vị 48 mã, nên đổi chữ ở tiêu đề và dòng Kết luận cho khỏi đọc thành giá tuyệt đối (PROTOCOL §8, 28/10).
    Thân bài giữ nguyên ("xu hướng tăng giá" ở đó có thể là giá thật). Chấm C1–C7 / E3 trên chữ gốc."""
    lines = t.split("\n")
    for k, v in TITLE_REL.items():
        lines[0] = lines[0].replace(f"[DỰ BÁO 5 PHIÊN: {k}]", f"[DỰ BÁO 5 PHIÊN: {v}]")
    if len(lines) > 1 and lines[-1].startswith("Kết luận:"):
        lines[-1] = KB_REL.sub(lambda m: f"{m.group(1)} {TITLE_REL[m.group(2).upper()].lower()}", lines[-1])
    return "\n".join(lines)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--facts", default=str(HERE / "live_fact_sheets.parquet"))
    ap.add_argument("--preds", default=str(HERE / "team_predictions"))
    ap.add_argument("--out", default=str(HERE / "explanations"))
    ap.add_argument("--sessions", nargs="+", required=True)
    a = ap.parse_args()
    assert sha((RUN / "lora/adapter_model.safetensors").read_bytes()) == LORA_SHA, "LoRA khác bản đã ghi ở §8"
    facts = pd.read_parquet(a.facts)
    facts["date"] = pd.to_datetime(facts["date"])
    rows = []
    for s in a.sessions:
        team_path = Path(a.preds) / s / "team.json"
        team = json.load(open(team_path, encoding="utf-8"))
        lab ={p["ticker"]: p["label"] for p in team["predictions"]}
        f = facts[facts["date"] == s].sort_values("ticker")
        assert set(f["ticker"]) == set(lab) and len(lab) == team["n_expected"], f"{s}: mã fact sheet khác team.json"
        rows.append(f.assign(session=s, label=f["ticker"].map(lab)))
    df = pd.concat(rows, ignore_index=True)
    pred = df["label"].map(CLS).to_numpy()

    ctx = json.loads((TM / "demo/head2_context.json").read_text(encoding="utf-8"))
    kb = {}
    for k, v in ctx["kich_ban"].items():
        kb[int(k)] = v
    cfg = json.load(open(RUN / "config.json", encoding="utf-8"))
    lm, tok, fast = H.load_lm(cfg["model"], cfg["max_len"], False, cfg["r"], 0)
    H.load_adapter(lm, str(RUN / "lora"))
    if fast is not None:
        fast.for_inference(lm)
    scenarios = []
    for c in pred:
        scenarios.append(kb[int(c)])
    encoded = text.encode(tok, df["fact_sheet_vi"].tolist(), scenarios)
    prompts = []
    for e in encoded:
        prompts.append(e["ids"])
    t0 = time.time()
    df["explanation_gen"] = ""
    for s, idx in df.groupby("session").groups.items():  # mỗi phiên sinh riêng: lô chỉ gồm 47 mã của phiên đó
        df.loc[idx, "explanation_gen"] = H.generate(lm, tok, [prompts[i] for i in idx], GEN_BS)
    print(f"sinh {len(df)} mẫu, {time.time() - t0:.0f}s", flush=True)

    import eval_head2 as E
    import transformers
    import unsloth
    ENV = f"unsloth {unsloth.__version__}, transformers {transformers.__version__}, torch {torch.__version__}"  # chữ chỉ lặp lại y hệt trên cùng môi trường
    res = E.check(df["explanation_gen"], pred, df, kb, ctx["tickers"])
    df["refuse"] = E.verify(res)
    assert market_wording("[DỰ BÁO 5 PHIÊN: TĂNG GIÁ]\nKết luận: Kịch bản tăng giá vượt thị trường.") == \
        "[DỰ BÁO 5 PHIÊN: MẠNH HƠN THỊ TRƯỜNG]\nKết luận: Kịch bản mạnh hơn thị trường."
    df["explanation"] = df["explanation_gen"].where(~df["refuse"], E.REFUSAL).map(market_wording)
    title_ok = []
    for t, c in zip(df["explanation_gen"], pred):
        title = H.TITLE[int(c)]
        title_ok.append(t.startswith(f"[DỰ BÁO 5 PHIÊN: {title}]"))
    df["title_ok"] = title_ok
    cs = [c for c in res.columns if c.startswith("C")]
    df = pd.concat([df, res[cs + ["ok", "against", "n_words"]].set_axis(df.index)], axis=1)

    os.makedirs(a.out, exist_ok=True)
    header_cols = " | ".join(cs)
    separator = "|---" * (len(cs) + 7) + "|"
    md = [f"# Head 2 trên phiên live (LoRA {RUN.name}, sha {LORA_SHA[:8]}, kịch bản = nhãn MHQc_live)", "",
          f"Sinh greedy, gen_bs {GEN_BS}, PC1, {time.strftime('%Y-%m-%d %H:%M')}. Chưa có lời giải thích tham chiếu nên chỉ có "
          "C1–C7 và bộ kiểm chứng.", "",
          "| Phiên | n | nhãn | Đạt C1–C7 | " + header_cols + " | Từ chối (E3) | Ngược kịch bản / đạt C7 | Số từ |",
          separator]
    for s, g in df.groupby("session"):
        meta = {"explanation_model": f"{RUN.name} (Qwen2.5-1.5B LoRA)", "lora_sha256": LORA_SHA,
                "fact_sheets_sha256": sha("\n".join(g["fact_sheet_vi"]).encode()), "gen": f"greedy, gen_bs {GEN_BS} trong từng phiên", "env": ENV,
                "wording": "tiêu đề + dòng Kết luận đổi sang so với thị trường (PROTOCOL §8, 28/10); chữ gốc ở explanations/<ngày>.parquet"}
        session_rows = g.drop(columns=["selected_facts_json"])
        session_rows.to_parquet(Path(a.out) / f"{s}.parquet", index=False)
        team_path = Path(a.preds) / s / "team.json"
        team = json.load(open(team_path, encoding="utf-8"))
        ex = g.set_index("ticker")["explanation"]
        team = team | meta | {"predictions": [p | {"explanation": ex[p["ticker"]]} for p in team["predictions"]]}
        out_path = Path(a.preds) / s / "team_with_expl.json"
        json.dump(team, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        ag = g[g["against"]]
        check_rates = " | ".join(f"{g[c].mean():.1%}" for c in cs)
        if len(ag):
            c7_against = ag["C7_honesty"].mean()
        else:
            c7_against = float("nan")
        md.append(f"| {s} | {len(g)} | {g['label'].value_counts().to_dict()} | **{g['ok'].mean():.1%}** | "
                  + check_rates
                  + f" | {g['refuse'].mean():.1%} | {len(ag)} / {c7_against:.0%}"
                  + f" | {int(g['n_words'].median())} |")
    md += ["", f"Tất cả {len(df)} mẫu: đạt C1–C7 {df['ok'].mean():.1%}, từ chối {df['refuse'].mean():.1%}, "
           f"tiêu đề khớp nhãn {df['title_ok'].mean():.1%}."]
    report_path = Path(a.out) / f"REPORT_{a.sessions[0]}_{a.sessions[-1]}.md"
    report_text = "\n".join(md) + "\n"
    open(report_path, "w", encoding="utf-8").write(report_text)
    print("\n".join(md))


if __name__ == "__main__":
    main()
