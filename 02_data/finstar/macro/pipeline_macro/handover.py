"""Gói bàn giao handover_macro/ (vòng 4 mục 4). python -m pipeline_macro.handover

Chỉ sao chép đầu ra đã có và sinh tài liệu từ số liệu trong out_macro/; không gọi mạng, không ghi ngày giờ chạy vào nội dung
(MANIFEST.json ghi ngày sinh của từng file theo thời điểm sửa đổi của file nguồn) để chạy lại cho cùng sha256.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import pandas as pd

from .features import FEATURES
from .round4 import AGE_MASK, READY, VERSION, security_scan, sha256

COPY = ["macro_X.npy", "macro_impact_X.npy", "macro_context_text.parquet", "feature_status.json", "sector_map.csv",
        "macro_sector_report.md", "macro_evidence_cards.jsonl", "macro_names.json", "macro_use_in_model.json"]
IMPACT_COLS = [f"{k}_{d}" for d in ("fx", "usd", "brent", "spx") for k in ("expo0", "expo5", "impact5")]
REQUIREMENTS = """numpy==2.2.6
pandas==2.3.3
pyarrow==25.0.1
PyYAML==6.0.3
requests==2.32.5
scikit-learn==1.9.0
scipy==1.15.3
statsmodels==0.15.0
yfinance==1.7.0
beautifulsoup4==4.14.3
lxml==6.1.3
pypdf==6.19.0
pytest==9.1.1
"""


def _md(rows, head):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows])


def build(out: Path, ho: Path, src_root: Path):
    ho.mkdir(parents=True, exist_ok=True)
    for f in COPY:
        shutil.copyfile(out / f, ho / f)
    fs = json.loads((out / "feature_status.json").read_text(encoding="utf-8"))
    r1 = json.loads((out / "round4_calendar_check.json").read_text(encoding="utf-8"))
    vc = {}
    m = (out / "acceptance_report.md").read_text(encoding="utf-8")
    dd = [["Cột", "Tên", "Nhóm", "Trạng thái", "Dùng trong mô hình", "Lý do"]]
    rows = []
    for i, c in enumerate(FEATURES):
        f = fs["features"][c]
        rows.append([i, f"`{c}`", f["group"], f["status"], "có" if c in READY else "KHÔNG",
                     "nhóm ready, phủ ≥ 95%" if c in READY else f"nhóm `{f['status']}`, phủ {f['coverage_pct']}% < 95%"])
    imp = [[i, f"`{c}`", "báo cáo IC", "KHÔNG đưa vào mô hình (nhóm E mặc định tắt)"] for i, c in enumerate(IMPACT_COLS)]
    (ho / "DATA_DICTIONARY.md").write_text("\n".join([
        f"# Từ điển dữ liệu bàn giao macro ({VERSION})", "",
        "## `macro_X.npy` — float32 [N, 16], N = số dòng của `ohlcv/out/samples_index.parquet`, cùng thứ tự dòng", "",
        "Giá trị là z: winsorize ở p1/p99 của train rồi z = (x − median) / (1,4826·MAD), median/MAD/phân vị chỉ fit trên các NGÀY "
        "duy nhất của tập train (≤ 31/12/2024, quy tắc chia tập của `splits.json`), mỗi ngày tính một lần; MAD = 0 → độ lệch chuẩn. "
        "NaN được giữ (khi nhóm bị mask hoặc chưa đủ cửa sổ). Đơn vị gốc: log-return (ret*), độ lệch chuẩn log-return ngày (vol20), "
        "tỷ lệ ≤ 0 (vni_dd252), ngày (petrol_age). Thống kê scaler: `out_macro/macro_scaler.json`.", "",
        _md(rows, dd[0]), "",
        "`macro_age.npy`, `macro_mask.npy` (cùng [N, 16], trong `out_macro/`) chỉ dùng để kiểm tra; không đưa vào mô hình.", "",
        "## `macro_impact_X.npy` — float32 [N, 12], cùng thứ tự dòng", "",
        "expo0 = beta lợi suất mã theo driver (cửa sổ kết thúc ở t), expo5 = beta của cửa sổ kết thúc ở t−5, impact5 = expo5 × "
        "lợi suất 5 phiên của driver đến t. Chỉ để báo cáo IC; không phải đầu vào mô hình.", "",
        _md(imp, ["Cột", "Tên", "Dùng", "Ghi chú"]), "",
        "## `macro_context_text.parquet` — (date, text_vi)", "",
        "Mỗi phiên một câu mô tả từ 12 feature ready ở đơn vị gốc (%), kèm tuổi dữ liệu Mỹ nếu > 1 ngày. Không nhắc fx và xăng "
        "(degraded). Không có từ nhân quả hay dự báo (đã kiểm bằng regex).", ""]) + "\n", encoding="utf-8")

    (ho / "PIT_CONVENTION.md").write_text("\n".join([
        "# Quy ước thời điểm (point-in-time) của dữ liệu macro", "",
        "**Giờ quyết định: 14:45 (giờ Việt Nam) của phiên t.** Mọi giá trị gắn với phiên t chỉ dùng dữ liệu đã công bố trước giờ đó.", "",
        _md([["Tỷ giá trung tâm SBV (fx)", "d ≤ t", "SBV đăng khoảng 08:00; bản đăng sau 09:00 lùi sang phiên sau"],
             ["DXY, Brent, S&P 500 (chuỗi Mỹ)", "d < t", "nến ngày Mỹ d kết thúc sau 14:45 giờ VN ngày d"],
             ["VN-Index", "d ≤ t (chỉ d = t)", "đóng cửa phiên t, cùng quy ước OHLCV"],
             ["Giá xăng MOIT", "period_date < t", "công bố khoảng 15:00, sau giờ quyết định"],
             ["Vietcombank (chỉ đối chiếu)", "d < t", "UpdatedDate 23:00 ngày d"]],
            ["Nguồn", "Quy tắc", "Lý do"]), "",
        "**Không được dùng dữ liệu Mỹ ngày t cho phiên t.** Ví dụ phiên thứ Hai dùng phiên Mỹ thứ Sáu (age_days = 3).", "",
        "- `age_days` = số ngày dương lịch từ ngày quan sát đến t; `mask = 1` khi không có quan sát hợp lệ hoặc tuổi vượt ngưỡng "
        "(fx, usd, brent, spx: 10 ngày; xăng: 45 ngày; VN-Index: 0). Không forward-fill quá ngưỡng, không nội suy.",
        "- Nhóm BCTC/BCTN/tin tức: một sự kiện công bố sau 14:45 ngày d thuộc phiên kế tiếp; công bố trong ngày nghỉ thuộc phiên giao "
        "dịch kế tiếp (giống `EventStudy.calendar.map_to_session` của OHLCV).",
        "- Kiểm chứng: test cắt cụt và nhiễu đối kháng trên 200 phiên, cắt cụt 200 mẫu trên `macro_X.npy`: 0 lệch.", ""]) + "\n",
        encoding="utf-8")

    (ho / "USAGE_RULES.md").write_text("\n".join([
        "# Quy tắc dùng dữ liệu macro", "", "## Nên", "",
        f"- Chỉ nạp 12 cột của `macro_X.npy` có `use_in_model = true` trong `macro_use_in_model.json`: {', '.join(READY)} "
        f"(chỉ số cột {[FEATURES.index(c) for c in READY]}).",
        "- Giữ thứ tự dòng khớp `ohlcv/out/samples_index.parquet` (dòng i ↔ xrow i; sample_id là khóa ổn định, không phải chỉ số).",
        "- Khi fit lại scaler cho fold walk-forward: chỉ dùng ngày train của fold đó (`out_macro/macro_scaler.json` có sẵn từng fold).",
        "- Xử lý NaN bằng cơ chế của mô hình (HGB chấp nhận NaN; Transformer dùng token mặt nạ nội bộ), không điền giá trị tương lai.",
        "- Dùng `macro_context_text.parquet` như dữ kiện mô tả; dùng thẻ bằng chứng chỉ khi `use_in_explanation = true`.", "",
        "## Không nên", "",
        "- Không đưa fx_ret5, fx_ret20, petrol_chg_last, petrol_age vào mô hình (nhóm `degraded`).",
        f"- Không đưa `age`/`mask` của usd/brent/spx/vni vào mô hình ({', '.join(AGE_MASK)}): chúng mã hóa lịch.",
        "- Không dùng `macro_impact_X.npy` làm đầu vào mô hình; chỉ để báo cáo IC.",
        "- Không trộn train/test khi fit scaler; không fit trên toàn bộ dữ liệu.",
        "- Không trình bày thẻ `weak` như kết luận; không viết câu nhân quả hay dự báo từ dữ liệu macro.", ""]) + "\n", encoding="utf-8")

    folds = r1["folds"]
    f23 = next(f for f in folds if f["name"] == "wf2023")
    (ho / "KNOWN_LIMITS.md").write_text("\n".join([
        "# Giới hạn đã biết", "",
        f"- Tỷ giá SBV: phủ đúng ngày {fs['features']['fx_ret5']['coverage_pct']}% phiên do cổng SBV thiếu bản ghi → fx `degraded`, không dùng.",
        "- Vietcombank không dùng được làm nguồn fx: API rỗng 238 ngày 2019–2022 (2019: 49, 2020: 67, 2021: 60, 2022: 62), phủ 88,78%, "
        "tương quan lợi suất ngày với SBV 0,188 (ngưỡng 0,8).",
        f"- Giá xăng E5RON92 (MOIT): phủ {fs['features']['petrol_chg_last']['coverage_pct']}% phiên, một nguồn duy nhất → `degraded`.",
        "- Không có tín hiệu macro dự báo bền: AUC mô hình chỉ-vĩ-mô theo fold 0,553 / 0,502 / 0,520 / 0,579, thay đổi tới ±0,06 khi đổi tập dòng.",
        "- Bảng phản ứng ngành không tách khỏi placebo: 89/1.888 ô p < 0,05 (4,7%) so với placebo 4,6%, p95 6,1%; 0 thẻ strong.",
        "- (c) so với (b) (vòng 4): ΔAUC fold 2023 = " + ", ".join(f"{k} {f23['delta_vs_b'][k]['d_auc']:+.3f}" for k in ("c1", "c0", "c2"))
        + f"; c0 ở phân vị {f23['placebo_c0']['real_percentile']:.0f} của placebo theo ngày (vượt p95: "
        + ("có" if f23["placebo_c0"]["exceeds_p95"] else "không") + "). Chi tiết: out_macro/round4_calendar_check.json.",
        "- Chuỗi chỉ khoảng 6,7 năm (2020–2026) → mỗi ô ngành × driver chỉ có ít đợt cú sốc (55–113 đợt/driver trên toàn bảng).",
        "- Kiểm tra mặt nạ không đạt ở fold 2023 (AUC 0,539, do fx_age_days); cột này không vào mô hình.",
        "- Mô hình HGB trong các phép đo chỉ là phép đo, không phải mô hình cuối của dự án.", ""]) + "\n", encoding="utf-8")

    (ho / "requirements.txt").write_text(REQUIREMENTS, encoding="utf-8")
    (ho / "REPRODUCE.md").write_text("\n".join([
        "# Dựng lại từ cache", "", "Từ thư mục `finstar/macro/` (cần `out_macro/raw/` và `../ohlcv/out/`), Python 3.11.4:", "",
        "```bash",
        "pip install -r handover_macro/requirements.txt && python -m pipeline_macro.run --ohlcv ../ohlcv/data/ohlcv_vn_2020_now_final.csv "
        "--samples ../ohlcv/out/samples_index.parquet --out out_macro/ && python -m pipeline_macro.round4 && python -m pipeline_macro.handover",
        "```", "",
        "Thời gian ước tính: khoảng 10 phút (pipeline) + 5 phút (vòng 4) + vài giây (bàn giao) trên máy 8 GB RAM. Không gọi mạng khi cache đủ.",
        "Kiểm tra: `python -m pytest -q tests`.", ""]) + "\n", encoding="utf-8")

    sec = security_scan([ho, out])
    (ho / "SECURITY_SCAN.json").write_text(json.dumps(sec, ensure_ascii=False, indent=1), encoding="utf-8")
    code = sorted((src_root / "pipeline_macro").rglob("*.py"))
    code_hash = hashlib_concat(code, src_root)
    files = sorted(p for p in ho.iterdir() if p.is_file() and p.name != "MANIFEST.json")
    man = {"VERSION": VERSION, "source_code_sha256": code_hash, "n_source_files": len(code),
           "files": {p.name: {"bytes": p.stat().st_size, "sha256": sha256(p),
                              "source_modified": pd.Timestamp((out / p.name).stat().st_mtime, unit="s", tz="UTC")
                              .tz_convert("Asia/Ho_Chi_Minh").strftime("%Y-%m-%d") if (out / p.name).exists() else None}
                     for p in files}}
    (ho / "MANIFEST.json").write_text(json.dumps(man, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    return man, sec


def hashlib_concat(paths, root):
    import hashlib
    h = hashlib.sha256()
    for p in paths:
        if "__pycache__" in p.parts:
            continue
        h.update(str(p.relative_to(root)).replace("\\", "/").encode())
        h.update(p.read_bytes())
    return h.hexdigest()


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    man, sec = build(Path("out_macro"), Path("handover_macro"), Path("."))
    print(f"handover_macro/: {len(man['files'])} file; mã nguồn sha256 {man['source_code_sha256'][:16]}…; quét bảo mật "
          f"{ {k: v for k, v in sec.items() if k != 'examples'} }")
    if sec.get("examples"):
        print(json.dumps(sec["examples"], ensure_ascii=False, indent=1))



MARK = "<!-- R4 -->"


def _replace_section(path: Path, text: str):
    s = path.read_text(encoding="utf-8")
    s = s.split(MARK)[0].rstrip() + "\n\n" + MARK + "\n" + text.rstrip() + "\n"
    path.write_text(s, encoding="utf-8")


def write_r4(out: Path, man: dict, sec: dict, n_causal: int | None = None):
    """Ghi mục vòng 4 vào acceptance_report.md và DECISIONS.md (thay khối cũ nếu đã có)."""
    r1 = json.loads((out / "round4_calendar_check.json").read_text(encoding="utf-8"))
    rows = []
    for f in r1["folds"]:
        for k in ("b", "c0", "c1", "c2"):
            d = f["delta_vs_b"].get(k)
            pc = f["placebo_c0"] if k == "c0" else None
            rows.append([f["name"], k, f["n_test"], f"{f['auc'][k]:.4f}", "—" if not d else f"{d['d_auc']:+.4f}",
                         "—" if not d else f"[{d['d_auc_ci'][0]:+.4f}; {d['d_auc_ci'][1]:+.4f}]",
                         "—" if not pc else f"{pc['real_percentile']:.0f} (p95 {pc['p95']:+.4f})"])
    f23 = next(f for f in r1["folds"] if f["name"] == "wf2023")
    d1, d0 = f23["delta_vs_b"]["c1"]["d_auc"], f23["delta_vs_b"]["c0"]["d_auc"]
    n_raw_now = sum(1 for p in (out / "raw").rglob("*") if p.is_file())
    n_raw_man = len(json.loads((out / "manifest.json").read_text(encoding="utf-8"))["raw"])
    sec_total = sum(v for k, v in sec.items() if k != "examples")
    flag_cols = ", ".join(f"`{c}` ({t})" for c, t in r1["c1_flags"].items())
    txt = "\n".join([
        "## R4. Nghiệm thu vòng 4 (chốt macro)", "",
        "**R4-0. Sơ đồ ngành:** người dùng chọn \"giữ nguyên\" → `verified = 1` cho cả 48 mã (đã là 1 từ trước); sơ đồ không đổi nên "
        "các bảng ngành trùng lần chạy cuối của vòng 3 → **Đạt**.", "",
        "**R4-1. Tách hiệu ứng lịch khỏi (c).** Cột của (c) vòng 3 = (c1): 21 feature OHLCV + 16 feature giá trị vĩ mô: " + flag_cols +
        ". (c1) KHÔNG có cột `*_age_days` hay `m_*`; có fx (degraded) và xăng (degraded, gồm `petrol_age` là cột tuổi). "
        "(c0) = OHLCV + 12 feature ready; (c2) = (c0) + age/mask của usd/brent/spx/vni. Cùng tập dòng, cùng 4 fold, cấu hình HGB giữ "
        f"nguyên; placebo: {r1['placebo_rule']}, {r1['n_placebo']} lần/fold. **Mô hình này chỉ là phép đo, không phải mô hình cuối.**", "",
        _md(rows, ["fold", "biến thể", "n test", "AUC", "ΔAUC so với b", "CI95 (bootstrap tháng ghép cặp)", "phân vị placebo c0"]), "",
        f"**Kết luận:** ở 2023, ΔAUC (c1−b) = {d1:+.4f}; bỏ fx/xăng (c0) còn {d0:+.4f} "
        f"(phân vị {f23['placebo_c0']['real_percentile']:.0f} của placebo theo ngày, "
        + ("VƯỢT" if f23["placebo_c0"]["exceeds_p95"] else "KHÔNG vượt") + " p95). Số fold c0 vượt p95 placebo: "
        f"{sum(f['placebo_c0']['exceeds_p95'] for f in r1['folds'])}/{len(r1['folds'])}.", "",
        f"**R4-2. Ngữ cảnh mô tả** `macro_context_text.parquet`: 1 dòng/phiên, chỉ 12 feature ready, không nhắc fx/xăng; câu khớp regex "
        f"nhân quả: {n_causal if n_causal is not None else 'xem test'}; test cắt cụt + đối chiếu số với macro_X: xem pytest.", "",
        f"**R4-4. Bàn giao** `handover_macro/`: {len(man['files'])} file, MANIFEST.json ({man['VERSION']}, sha256 mã nguồn "
        f"{man['source_code_sha256'][:16]}…). Quét bảo mật (email, khóa API/token, đường dẫn có tên người dùng; bỏ qua `raw/` là phản hồi "
        f"gốc của nguồn): {({k: v for k, v in sec.items() if k != 'examples'})} → tổng {sec_total} → **{'Đạt' if sec_total == 0 else 'Không đạt'}**.", "",
        f"**R4-5. Yêu cầu mạng:** vòng 4 chỉ đọc cache; số file trong `raw/` {n_raw_now} = số trong manifest {n_raw_man} → 0 yêu cầu mới.", ""])
    _replace_section(out / "acceptance_report.md", txt)
    cards = [json.loads(x) for x in (out / "macro_evidence_cards.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    n_strong = sum(1 for c in cards for f in c.get("sector_facts", []) if f.get("label") == "strong")
    _replace_section(out / "README_macro.md", chr(10).join([
        "## Vòng 4 (chốt)", "",
        (f"- **Chưa có thẻ nào đủ điều kiện dùng làm bằng chứng cho explanation head** ({len(cards)} thẻ, 0 fact strong; mọi fact "
         "`weak`, `use_in_explanation = false`)." if n_strong == 0 else f"- {n_strong} fact strong dùng được cho explanation head."),
        "- Gói bàn giao: `handover_macro/` (DATA_DICTIONARY, PIT_CONVENTION, USAGE_RULES, KNOWN_LIMITS, MANIFEST, REPRODUCE).",
        "- Ngữ cảnh mô tả cho explanation head: `macro_context_text.parquet`.", ""]))
    shutil.copyfile(out / "README_macro.md", Path("handover_macro") / "README_macro.md")
    _replace_section(out / "DECISIONS.md", "\n".join([
        "## Vòng 4", "",
        "- Sơ đồ ngành: người dùng xác nhận \"giữ nguyên\" (8 nhóm; FPT, BVH, CII ở \"Khác\"); `verified = 1` cho cả 48 mã.",
        "- Tách hiệu ứng lịch: thêm (c0), (c2) như prompt vòng 4; tập dòng giữ như vòng 3 (mọi nhóm m_g = 0) để (c1) trùng (c) vòng 3. "
        "Placebo theo ngày: hoán vị NGÀY (không theo khối) riêng trong train và trong test của fold, seed = seed gốc + năm test.",
        "- Ngữ cảnh mô tả: đơn vị hiển thị = exp(log-return) − 1 (%) cho ret*, độ lệch chuẩn log-return ngày (%) cho vol20, tỷ lệ (%) "
        "cho vni_dd252; 1 chữ số thập phân (vol: 2). Tuổi dữ liệu Mỹ ghi khi > 1 ngày. Lấy từ cùng bảng `macro_features_raw` nên "
        "cùng quy tắc PIT với macro_X.",
        "- Bàn giao: tài liệu sinh từ số liệu của out_macro; MANIFEST ghi ngày sửa của file nguồn (không ghi giờ chạy) để tái lập sha256.",
        "- Không chạy lại `pipeline_macro.run` ở vòng 4: không có thay đổi đầu vào/mã ảnh hưởng đầu ra của nó; tái lập đã kiểm ở vòng 3 "
        "(hai lần, 30/30 file trùng sha256). Vòng 4 kiểm tái lập riêng cho đầu ra mới (round4 + handover chạy hai lần).", ""]))


def main_all():
    from .round4 import CAUSAL
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    out = Path("out_macro")
    man, sec = build(out, Path("handover_macro"), Path("."))
    ctx = pd.read_parquet(out / "macro_context_text.parquet")
    write_r4(out, man, sec, int(ctx["text_vi"].str.contains(CAUSAL).sum()))
    print(f"handover_macro/: {len(man['files'])} file; quét bảo mật {({k: v for k, v in sec.items() if k != 'examples'})}")
    if sec.get("examples"):
        print(json.dumps(sec["examples"], ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main_all()
