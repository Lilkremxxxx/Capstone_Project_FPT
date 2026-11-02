"""Gắn nhãn sắc thái tiêu đề tin (tone −2..2) bằng Gemini qua agy (NHAT_KY_LAPTOP.md §20).
Dùng lại runner chuẩn GroundTruth/scripts/13_l2_run_fast.py (kill cả nhóm tiến trình, xoá .db-wal, không plan mode,
nghỉ khi hết quota 5 giờ, loại tài khoản dưới --min-weekly); chỉ thay prompt và cách đọc kết quả.

python agy_tone_run.py --accounts acc1,acc2,acc4,acc5,acc6 --min-weekly 50
  ->  Seperate_task/data/news_tone/out/batch_*.json  (+ runs.tsv)
"""
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = HERE.parent / "data/news_tone"
spec = importlib.util.spec_from_file_location("l2fast", HERE.parents[2] / "GroundTruth/scripts/13_l2_run_fast.py")
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)
RULES = (D / "prompt_tone.md").read_text(encoding="utf-8")


def build_prompt(batch_text):
    return f"{RULES}\n\nINPUT JSON:\n{batch_text}"


def parse(out, ids):
    s, e = out.find("["), out.rfind("]")
    items = json.loads(out[s:e + 1])
    if [str(it.get("sample_id")) for it in items] != ids:
        raise ValueError("sample_id mismatch")
    if any(it.get("tone") not in (-2, -1, 0, 1, 2) for it in items):
        raise ValueError("tone out of range")
    return [{"sample_id": str(it["sample_id"]), "tone": int(it["tone"])} for it in items]


L.build_prompt, L.parse = build_prompt, parse

if __name__ == "__main__":
    if not any(a.startswith("--req") for a in sys.argv):
        sys.argv += ["--req", str(D / "requests"), "--out", str(D / "out")]
    L.main()
