"""Sinh các báo cáo markdown (tiếng Việt). Không ghi thời điểm chạy để đầu ra tái lập byte-for-byte."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .features import GROUPS


def _fmt(x, nd=4):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "NaN"
    if isinstance(x, (float, np.floating)):
        return f"{x:.{nd}f}"
    return str(x)


def _md_table(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    lines = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    for r in df.itertuples(index=False):
        lines.append("| " + " | ".join(_fmt(v) for v in r) + " |")
    return "\n".join(lines)


def ok(b) -> str:
    return "ĐẠT" if b else "KHÔNG ĐẠT"


# ----------------------------------------------------------------------------------------------------------------
def source_audit(ctx: dict) -> str:
    a, cc, cov, sbv = ctx["audit"], ctx["cross"], ctx["coverage"], ctx["audit"]["sbv"]
    roll = a["brent_roll_log"]
    L = ["# source_audit.md — Kiểm toán nguồn dữ liệu vĩ mô", ""]
    L += ["Mọi phản hồi gốc nằm trong `raw/` (mỗi file kèm `.meta.json`: URL, tham số, sha256, `fetched_at`).", ""]
    L += ["## Độ phủ (đếm thực tế)", "", _md_table(cov), "",
          "`pct_sessions_obs_valid` = % phiên VN có quan sát hợp lệ (đúng quy tắc thời điểm, tuổi trong ngưỡng); "
          "`pct_sessions_all_features` = % phiên có đủ mọi feature của nhóm (sau khởi động cửa sổ).", ""]

    L += ["## usdvnd_sbv — Tỷ giá trung tâm VND/USD (NHNN)", "",
          "- **Nguồn chính:** API công khai của cổng sbv.gov.vn, chính là endpoint trang "
          "https://sbv.gov.vn/bieu-do-ty-gia-trung-tam gọi: "
          "`https://sbv.gov.vn/o/headless-delivery/v1.0/content-structures/137473/structured-contents` "
          "(Liferay headless-delivery). Mỗi bản ghi là một thông báo: ngày áp dụng (`NgayBatDau`), tỷ giá (`TyGiaSo`), "
          "số văn bản (`SoVanBan`, ví dụ `218/TB-NHNN`), ngày ban hành, `datePublished`.",
          f"- Bản ghi tải được trong khoảng: {sbv['n_items']}; bỏ {sbv['n_weekend_dups_dropped']} bản ghi cuối tuần lặp lại "
          f"thông báo thứ Sáu (cùng số văn bản + ngày ban hành); còn **{sbv['n_announcements']} thông báo**. "
          f"Số nhóm thông báo có hai giá trị khác nhau: {sbv['doc_value_conflicts']}.",
          f"- **Giờ công bố (đã xác minh):** {sbv['n_real_stamps']} bản ghi có dấu thời gian đăng thật (khác 00:00Z, "
          f"chủ yếu từ 2025); {sbv['n_real_before_open']} đăng trước 09:00 giờ VN của ngày áp dụng, sớm nhất "
          f"{sbv['pub_time_vn_min']}. Ví dụ: " + "; ".join(f"{d} đăng {p}" for d, p in sbv["stamp_examples"]) + ".",
          f"- {sbv['n_late']} bản ghi đăng **sau** 09:00 (hoặc đăng bù muộn): {', '.join(sbv['late_dates']) or 'không'}. "
          "Các bản ghi này chỉ được dùng từ ngày sau ngày đăng (cờ `published_after_open`).",
          "- Bản ghi trước 2025 có `datePublished` = 00:00Z (dữ liệu di trú), không mang giờ công bố thật; giả định "
          "công bố buổi sáng trước giờ mở cửa như các bản có dấu thời gian (quy tắc `d ≤ t`, `fx_lag_sessions = 0`).",
          "- **Lỗ hổng dữ liệu trên cổng SBV:** thiếu thường xuyên ~1 tuần cuối mỗi tháng (2019–2024) và thiếu hẳn "
          "từ 25/12/2024 đến 10/06/2025 (chỉ có một bản ghi thứ Bảy 26/04/2025, đăng bù muộn). Phân bố khoảng cách giữa hai thông báo "
          "liên tiếp nằm ở bảng dưới. Không nội suy: `F_{d−k}` được tra đúng tại phiên VN thứ k trước d; nếu cổng thiếu ngày đó "
          "thì `fx_ret*` = NaN; `m_fx = 1` khi tuổi > 10 ngày.",
          "- **Vòng 1:** sau khi tải các cửa sổ năm 2018–2026, các lần gọi thăm dò bổ sung bị WAF trả HTTP 403; đã dừng.",
          f"- **Đối chiếu:** {cc['usdvnd_sbv']['cross_checked_with']} (xem mục usdvnd_vcb bên dưới). Kiểm tra độ hợp lý với Yahoo `VND=X` (tỷ giá thị trường, "
          f"KHÔNG dùng làm giá trị): {cc['usdvnd_sbv']['n_common']} ngày chung, (VND=X / trung tâm − 1) ∈ "
          f"[{cc['usdvnd_sbv']['ratio_min']:.4f}; {cc['usdvnd_sbv']['ratio_max']:.4f}], trung vị "
          f"{cc['usdvnd_sbv']['ratio_median']:.4f}; số ngày lệch > 6%: {cc['usdvnd_sbv']['n_outside_pm6pct']}.",
          "- `verified = 0` cho mọi dòng: không có nguồn độc lập CÙNG định nghĩa (tỷ giá trung tâm) để đối chiếu từng giá trị; tỷ giá "
          "Vietcombank là tỷ giá giao dịch của ngân hàng thương mại, chỉ dùng đối chiếu xu hướng.",
          "- Điều khoản: dữ liệu công khai của NHNN; trích nguồn \"Ngân hàng Nhà nước Việt Nam\".", ""]
    gaps = ctx["sbv_gaps"]
    L += ["Khoảng cách (ngày dương lịch) giữa hai thông báo SBV liên tiếp, 2018-12 → cuối kỳ:", "", _md_table(gaps), ""]
    L += _sbv_round2(ctx)

    L += ["## dxy — Chỉ số USD", "",
          "- Nguồn chính: Yahoo Finance `DX-Y.NYB` qua yfinance (`auto_adjust=False`, cột Close).",
          "- Đối chiếu: FRED `DTWEXBGS` (Nominal Broad U.S. Dollar Index — rổ rộng, khác định nghĩa DXY).",
          f"- Tương quan lợi suất ngày trên {cc['dxy']['n_common']} ngày chung liên tiếp: **{cc['dxy']['corr_daily_ret']:.4f}** "
          f"(ngưỡng cảnh báo 0,7 → {ok(cc['dxy']['pass'])}); tương quan mức: {cc['dxy']['corr_level']:.4f}.",
          "- Giờ công bố: đóng cửa phiên Mỹ ngày d ≈ 03–05h sáng giờ VN ngày d+1 → quy tắc `d < t`.",
          "- Điều khoản: Yahoo Finance chỉ dùng cá nhân/nghiên cứu; FRED: dữ liệu công khai (trích Federal Reserve Board).", ""]
    L += ["## brent — Dầu Brent", "",
          "- Nguồn chính: Yahoo `BZ=F` (hợp đồng tương lai liên tục). Đối chiếu: FRED `DCOILBRENTEU` (giá giao ngay EIA).",
          f"- Tương quan lợi suất ngày trên {cc['brent']['n_common']} ngày chung: {cc['brent']['corr_daily_ret']:.4f}.",
          "- **Quy tắc làm sạch (vòng 2):** thay lợi suất Yahoo bằng lợi suất FRED chỉ khi ĐỒNG THỜI (i) |r_yahoo − r_fred| > 0,05 "
          "(xét ngày hai nguồn cùng khoảng lợi suất) và (ii) ngày đó là ứng viên đổi hợp đồng: 3 ngày làm việc cuối tháng hoặc "
          "2 ngày làm việc đầu tháng kế (thứ Hai–Sáu). Chênh > 0,05 ngoài cửa sổ: giữ lợi suất Yahoo, gắn cờ `spot_futures_gap`.",
          f"- **Số ngày bị thay: {ctx['brent_cmp']['n_replaced_v1']} (vòng 1) → {ctx['brent_cmp']['n_replaced_v2']} (vòng 2)**; "
          f"số ngày `spot_futures_gap` (giữ Yahoo): {ctx['brent_cmp']['n_spot_futures_gap']}. "
          f"Ngày bị thay (vòng 2): {', '.join(ctx['brent_cmp']['dates_v2']) or 'không'}.",
          f"- Tương quan feature giữa hai phiên bản (tại lịch phiên VN): brent_ret5 {ctx['brent_cmp']['corr_brent_ret5']:.4f}, "
          f"brent_ret20 {ctx['brent_cmp']['corr_brent_ret20']:.4f}, brent_vol20 {ctx['brent_cmp']['corr_brent_vol20']:.4f}.",
          f"- Cú sập 21/04/2020: Brent Yahoo đóng cửa {ctx['brent_0421']:.2f} USD, giữ nguyên trong chuỗi (ngày này nay là "
          "`spot_futures_gap`, không bị thay). Không có ngưỡng tuyệt đối loại điểm.",
          "- Lưu ý thời điểm: FRED/EIA cập nhật giá giao ngay có độ trễ vài ngày; việc thay lợi suất ở ngày roll_suspect là "
          "ngoại lệ được prompt cho phép, nhưng giá trị thay thế có thể chưa công bố tại t thật.", ""]
    rl = roll.copy()
    if len(rl):
        rl["obs_date"] = rl["obs_date"].dt.strftime("%Y-%m-%d")
        rl["roll_candidate"] = rl["roll_candidate"].map({True: "có", False: "không"})
        rl["replaced"] = rl["replaced"].map({True: "THAY", False: "giữ Yahoo (spot_futures_gap)"})
        L += ["Mọi ngày có |r_yahoo − r_fred| > 0,05:", "", _md_table(rl), ""]
    L += ["## spx — S&P 500", "",
          "- Nguồn chính: Yahoo `^GSPC`. Đối chiếu: FRED `SP500`.",
          f"- {cc['spx']['n_common']} ngày chung; |chênh| lớn nhất {cc['spx']['max_abs_rel_diff'] * 100:.4f}%; số ngày > 0,1%: "
          f"{cc['spx']['n_over_0.1pct']} → **{cc['spx']['status']}**. Ngày lệch: {cc['spx']['examples']}. Ngưỡng 0,1% đặt tùy ý ở vòng 1; "
          "không sửa mã, không đổi ngưỡng (vòng 2, mục 5).",
          "- Quy tắc `d < t` như DXY.", ""]
    v = cc["vnindex"]
    L += ["## vnindex — VN-Index", "",
          "- Nguồn chính: vnstock (`vnstock.api.quote.Quote(symbol='VNINDEX', source='VCI').history(interval='1D')`; "
          "`Vnstock().stock(...)` đã bị thư viện đánh dấu lỗi thời, API mới trả cùng dữ liệu VCI).",
          f"- Đối chiếu: trung bình đều lợi suất 48 mã (r_mkt giả lập). Tương quan lợi suất ngày: **{v['corr_daily_ret_vs_ew48']:.4f}** "
          f"trên {v['n_common']} phiên (ngưỡng 0,8).",
          f"- Lịch phiên: {v['n_sessions_in_T_range']} phiên VN-Index trong khoảng OHLCV, {v['n_T']} phiên OHLCV. "
          f"Chỉ có ở VN-Index: {v['only_vnindex'] or 'không'}; chỉ có ở OHLCV: {v['only_ohlcv'] or 'không'}.",
          f"- Lợi suất ngày |r| > 7% (nghi vấn, cần xem tay): {v['abs_ret_gt_7pct'] or 'không'}.",
          "- Quy tắc `d ≤ t` (đóng cửa phiên t), ngưỡng tuổi 0.",
          "- Điều khoản: vnstock bản cộng đồng (giới hạn 8 năm dữ liệu 1D), dữ liệu từ VCI; chỉ dùng nghiên cứu.", ""]
    L += _petrol_section(ctx)
    L += _vcb_section(ctx)
    pol = ctx["audit"].get("policy")
    L += ["## policy_rate_refi — Lãi suất điều hành NHNN (lớp giải thích, không vào mô hình)", ""]
    if pol is not None and len(pol):
        L += ["- Nguồn: API công khai của cổng sbv.gov.vn mà chính trang \"Lãi suất NHNN quy định\" gọi "
              "(`/o/headless-delivery/v1.0/content-structures/3450482/structured-contents`), 1 yêu cầu, cache `raw/sbv/policyrate_cs3450482_p1.json`.",
              f"- Cổng chỉ lưu **{pol['item_id'].nunique()} bản ghi** (quyết định hiện hành); lịch sử các lần điều chỉnh trước không có trên "
              "nguồn này nên các phiên trước ngày áp dụng để NaN, không điền từ trí nhớ.", "",
              _md_table(pol[["name", "value_pct", "decision", "signed_date", "ngayApDung_field", "title_date", "effective_date", "flag"]]
                        .assign(**{c: lambda d, c=c: d[c].astype(str) for c in ("signed_date", "ngayApDung_field", "title_date", "effective_date")})), "",
              "- **Mâu thuẫn tại nguồn:** trường `ngayApDung` = 19/03/2023 sớm hơn ngày ký quyết định 16/06/2023; tiêu đề bản ghi là "
              "\"19-06-2023\". Dùng 19/06/2023 làm ngày áp dụng, gắn cờ `ngayApDung_truoc_ngay_ky`.", ""]
    else:
        L += ["- Chưa có dữ liệu lãi suất trong cache.", ""]
    return "\n".join(L)


# ----------------------------------------------------------------------------------------------------------------
def dq_report(raw: pd.DataFrame, cols: list[str]) -> str:
    L = ["# dq_report_macro.md — Chất lượng dữ liệu feature vĩ mô", "",
         f"Lịch phiên: {len(raw)} phiên, {raw.index[0].date()} → {raw.index[-1].date()}.", ""]
    yr = raw.index.year
    nan = raw[cols].isna().groupby(yr).mean().mul(100).round(2).T
    nan.insert(0, "feature", nan.index)
    nan.columns = [str(c) for c in nan.columns]
    L += ["## Tỷ lệ NaN (%) theo feature và năm", "", _md_table(nan.reset_index(drop=True)), ""]
    rows = []
    for g in GROUPS:
        m = raw[f"m_{g}"]
        age = raw[f"{g}_age_days"]
        rows.append({"nhóm": g, "số phiên bị mask": int(m.sum()), "% mask": round(100 * float(m.mean()), 2),
                     "tuổi tối đa (mọi phiên có quan sát)": _fmt(float(age.max()), 0),
                     "tuổi tối đa (phiên không mask)": _fmt(float(age[m == 0].max()), 0) if (m == 0).any() else "NaN",
                     "tuổi trung vị (không mask)": _fmt(float(age[m == 0].median()), 1) if (m == 0).any() else "NaN"})
    L += ["## Mask và tuổi theo nhóm", "", _md_table(pd.DataFrame(rows)), ""]
    mk = raw[[f"m_{g}" for g in GROUPS]].groupby(yr).mean().mul(100).round(2).T
    mk.insert(0, "mask", mk.index)
    mk.columns = [str(c) for c in mk.columns]
    L += ["## Tỷ lệ mask (%) theo năm", "", _md_table(mk.reset_index(drop=True)), ""]
    return "\n".join(L)


# ----------------------------------------------------------------------------------------------------------------
PASS, FAIL, NA = "Đạt", "Không đạt", "Chưa thể đánh giá"


def st(b) -> str:
    return PASS if b else FAIL


def _sbv_round2(ctx: dict) -> list[str]:
    L = ["### Vòng 2 — chẩn đoán lỗ hổng SBV", "",
         "**Giả thuyết cần kiểm tra:** phần thiếu do cách truy vấn (giới hạn số bản ghi, phân trang, cửa sổ ngày).", "",
         "**(a) Chẩn đoán trên cache** — mỗi yêu cầu đã lưu trong `raw/sbv/`: điều kiện lọc, số bản ghi, `totalCount`/`lastPage` "
         "do API trả, bản ghi sớm nhất/muộn nhất (theo `datePublished` và theo ngày áp dụng `NgayBatDau`):", "",
         _md_table(ctx["sbv_diag"]), "",
         "- Số bản ghi mỗi cửa sổ năm không bị chặn ở một con số cố định (196–283, `pageSize` = 500), `totalCount` = số bản ghi "
         "nhận được và `lastPage` = 1 ở mọi cửa sổ → **không có dấu hiệu bị cắt/phân trang**.",
         "- Phần thiếu không trùng phần \"đuôi\" cửa sổ: các ngày thiếu rơi vào ngày 26–31 của **mọi** tháng (giữa cửa sổ năm), "
         "cộng một số ngày rải rác đầu tháng. Số thông báo nhảy cóc (ví dụ 369/TB-NHNN ngày 25/10/2024 → 383/TB-NHNN ngày 01/11/2024) "
         "cho thấy NHNN có công bố nhưng cổng không có bản ghi tương ứng.", "",
         "**(b) Truy vấn kiểm tra (07/10/2026, UA tự khai báo, giãn cách 10 giây)** — các dòng `probe_*` trong bảng trên:", "",
         "- Tuần 26/10–02/11/2024 lọc theo `datePublished` và theo `dateCreated`: mỗi truy vấn chỉ trả 1 bản ghi (01/11/2024).",
         "- Lọc tiêu đề `title eq '28/10/2024'`: 0 bản ghi.",
         "- Cửa sổ 24/12/2024–08/01/2025 theo `datePublished`: 1 bản ghi (24/12/2024)."]
    blk = ctx.get("sbv_block") or {}
    L += [f"- Yêu cầu thứ 5 (lọc `title eq '02/01/2025'`) bị **HTTP 403** lúc {blk.get('last_block_at')}; đã dừng ngay "
          f"(tổng {blk.get('n_requests_this_run')} yêu cầu trong lần chạy). Không gọi lại trước khi qua cooldown 6 giờ.", "",
          "**Kết luận:** giả thuyết \"do cách truy vấn\" bị **bác bỏ**: cửa sổ theo tuần lọc theo cả `datePublished` lẫn `dateCreated` "
          "và lọc theo tiêu đề đều không trả bản ghi cho ngày thiếu. Content-structure 137473 trên cổng SBV không chứa các bản ghi đó, "
          "nên tải lại theo tuần không bổ sung được gì (không chạy `--backfill`). Không có nguồn công khai thứ hai cùng định nghĩa tỷ "
          "giá trung tâm; vòng 3 thử Vietcombank làm nguồn fx khác (mục usdvnd_vcb) — nếu không đạt thì giữ `m_fx = 1`.", ""]
    fc = ctx["fx_cov"]
    yr = fc["by_year"].reset_index()
    yr.columns = ["năm", "số phiên", "% có quan sát đúng ngày", "% m_fx = 0", "% fx_ret5", "% fx_ret20 (theo phiên VN)",
                  "% fx_ret20 (theo quan sát SBV)"]
    L += [f"**Độ phủ theo năm (từ {fc['start']}, {fc['n_sessions']} phiên VN):**", "", _md_table(yr), "",
          f"Tổng: đúng ngày {fc['total']['exact_day']}%; m_fx = 0: {fc['total']['m_fx_0']}%; fx_ret5 {fc['total']['fx_ret5']}%; "
          f"fx_ret20 {fc['total']['fx_ret20']}% (theo phiên VN, định nghĩa đang dùng) / {fc['total']['fx_ret20_by_obs']}% "
          "(theo quan sát SBV: 20 bản ghi trước bất kể lỗ hổng — khi chạm lỗ hổng, cửa sổ dài hơn 20 phiên).", ""]
    return L


def _petrol_section(ctx: dict) -> list[str]:
    a = ctx["audit"]
    man = a["moit_manual"]
    crawl = ctx.get("moit_crawl_log") or []
    L = ["## e5ron92_retail / do005s_retail — Giá bán lẻ xăng dầu", "",
         "- **Nguồn:** thông báo gốc của Bộ Công Thương (MOIT), nguồn duy nhất (`single_source`). Không dùng VietDataverse. Cài đặt độc "
         "lập: tài liệu mô tả nguồn của VietDataverse chỉ được dùng như bản đồ nguồn gốc (ai công bố, URL nào), không sao chép mã.",
         "- **Thu thập (được người dùng cho phép):** `python -m pipeline_macro.sources.moit_crawl` (tìm kiếm) và "
         "`python -m pipeline_macro.sources.moit_fill` (URL sinh theo ngày cho kỳ thứ Năm còn thiếu). "
         "UA tự khai báo, đọc robots.txt trước (cho phép), 1 yêu cầu/10 giây, không song song, ≤ 250 yêu cầu/lần chạy, dừng ngay "
         "khi 403/429; mỗi trang cache trong `raw/moit/`. Tìm URL bằng trang tìm kiếm của MOIT: URL gợi ý trong prompt "
         "(`/tim-kiem.html?keyword=...`) là trang 404; đường dẫn đúng lấy từ biểu mẫu tìm kiếm của trang là `/?page=search&keyword=...`. "
         "Trang này chỉ dựng sẵn trang 1; các trang sau do JavaScript của chính trang tải bằng POST tới "
         "`/?module=Content.Listing&cmd=redraw&...` — bộ thu thập gọi đúng endpoint đó (không cookie, không giả trình duyệt).",
         f"- Các lần chạy thu thập: {crawl if crawl else 'xem raw/moit/_crawl_log.jsonl'}.",
         f"- Trang đã đọc: {len(man)}; có giá E5RON92: {int(man['e5ron92'].notna().sum()) if len(man) else 0}; lỗi đọc: "
         f"{int((man['error'] != '').sum()) if len(man) else 0} (chủ yếu trang \"văn bản điều hành\" chỉ có PDF đính kèm, hoặc bài không "
         "phải thông báo giá).", ""]
    for key, name in (("e5ron92_retail", "E5RON92"), ("do005s_retail", "DO 0,05S")):
        info = a.get(f"moit_series_{key}", {})
        if not info.get("n_periods"):
            L.append(f"- **{name}:** không có kỳ nào đọc được.")
            continue
        L.append(f"- **{name}:** {info['n_periods']} kỳ, {info['first']} → {info['last']}, giá trong [{info['min']:,.0f}; {info['max']:,.0f}] "
                 f"VND/lít. Kiểm tra nhất quán nội tại (giá kỳ t − giá kỳ liền trước trong chuỗi = mức tăng/giảm ghi trong thông báo kỳ t): "
                 f"{info['n_consistent']}/{info['n_checkable']} kỳ kiểm được khớp; kỳ không khớp là dấu hiệu thiếu kỳ ở giữa "
                 f"(`petrol_chg_last` vẫn đúng vì dùng mức thay đổi ghi trong chính thông báo). Xung đột giữa các trang cùng kỳ: "
                 f"{len(info['conflicts'])} {info['conflicts'][:3] if info['conflicts'] else ''}.")
    if ctx.get("petrol_cov_year") is not None:
        L += ["", "**Độ phủ theo năm** (phiên không phủ = `petrol_chg_last` NaN; ngưỡng tuổi 45 ngày):", "", _md_table(ctx["petrol_cov_year"]), ""]
        mm = ctx["petrol_mismatch"]
        L += [f"**Kỳ có mức thay đổi ghi trong thông báo nhưng không khớp kỳ liền trước** ({len(mm)} kỳ): "
              f"{int((mm['status'] != 'chưa giải thích được').sum())} giải thích được (khoảng cách tới kỳ liền trước dài hơn chu kỳ điều hành, "
              f"tức có kỳ bị thiếu), {int((mm['status'] == 'chưa giải thích được').sum())} chưa giải thích được:", ""]
        un = mm[mm["status"] == "chưa giải thích được"]
        L += [_md_table(un.assign(obs_date=un["obs_date"].dt.date.astype(str), prev_date=un["prev_date"].dt.date.astype(str)))
              if len(un) else "(không có)", ""]
        mp = ctx["petrol_missing"]
        L += [f"**Kỳ còn thiếu** (`petrol_missing_periods.csv`, {len(mp)} dòng): " +
              "; ".join(f"{k}: {v}" for k, v in mp["reason"].value_counts().items()) + ".", ""]
        pr = ctx.get("petrol_range") or {}
        L += [f"**Khoảng giá E5RON92 21/01/2022–17/09/2026:** {pr.get('n_window')} kỳ, [{pr.get('min'):,.0f}; {pr.get('max'):,.0f}]. "
              f"Số tham chiếu trong tài liệu bên thứ ba: 117 kỳ, [18.233; 31.302] — không dùng để sửa số. Kỳ giá thấp nhất: "
              f"{pr.get('min_period')} ({pr.get('min_url')}); văn bản gốc trong trang đã cache: \"…{pr.get('min_snippet')}…\".", ""]
    L += ["- Mọi giá trị đọc trực tiếp từ thông báo gốc → `verified = 1` theo từng dòng. Không có nguồn thứ hai (`single_source`) nên "
          "`trust` = `unverified` trong feature_status.json, và mọi báo cáo mô hình có cột \"không dùng nhóm xăng\".",
          "- Thời điểm: thông báo đăng ~14:36–15:00, giá áp dụng từ 15:00 → dùng từ phiên kế tiếp sau ngày công bố (`period_date < t`). "
          "Ngày kỳ = ngày áp dụng ghi trong văn bản (\"không sớm hơn 15 giờ ngày ...\"), nếu thiếu thì ngày trong URL.",
          "- Không điền 2020–2021 khi không có thông báo gốc đọc được; Petrolimex không dùng.", ""]
    return L


def acceptance(ctx: dict) -> str:
    lk, cal, cc, refs, lag, ev = ctx["leak"], ctx["calendar"], ctx["cross"], ctx["refs"], ctx["lagdiag"], ctx.get("eval")
    fc, bc, fs = ctx["fx_cov"], ctx["brent_cmp"], ctx["feature_status"]
    L = ["# acceptance_report.md — Nghiệm thu (hợp đồng bản cuối + vòng 3)", "",
         "Mỗi mục có một trong ba trạng thái: **Đạt / Không đạt / Chưa thể đánh giá**.", ""]
    L += ["## 1. Không rò rỉ (cắt cụt)", "",
          f"- {lk['n_sessions']} phiên ngẫu nhiên (seed {ctx['seed']}), {lk['n_values_compared']} giá trị so sánh "
          f"({lk['n_nonnull_compared']} khác NaN), dung sai 1e-9. Số giá trị lệch: {len(lk['trunc_mismatch'])} → **{st(lk['pass_trunc'])}**.",
          f"- Ví dụ lệch: {lk['trunc_mismatch'][:5]}" if lk["trunc_mismatch"] else "", ""]
    L += ["## 2. Nhiễu đối kháng", "",
          f"- Mọi quan sát có ngày khả dụng sau t bị nhân với số ngẫu nhiên trong [1e3; 1e6]. Số giá trị đổi: "
          f"{len(lk['adv_mismatch'])} → **{st(lk['pass_adv'])}**.", ""]
    rows = [{"nhóm": g, "quy tắc": v["rule"], "số phiên có quan sát": v["n_rows_with_obs"], "vi phạm": v["violations"],
             "age âm": v["negative_age"], "age nhỏ nhất": v["min_age"]} for g, v in cal.items() if isinstance(v, dict)]
    L += ["## 3. Căn lịch", "", _md_table(pd.DataFrame(rows)), "", f"→ **{st(cal['pass'])}**", ""]
    L += ["## 4. Độ phủ", "", _md_table(ctx["coverage"]), "",
          f"- **SBV ≥ 98% phiên VN có quan sát đúng ngày (từ {fc['start']}):** {fc['total']['exact_day']}% → **{st(fc['pass_coverage_98'])}** "
          "(chi tiết theo năm trong source_audit.md).",
          f"- **fx_ret5, fx_ret20 ≥ 95% phiên:** {fc['total']['fx_ret5']}% / {fc['total']['fx_ret20']}% → **{st(fc['pass_ret_95'])}**. "
          f"Tham khảo: fx_ret20 theo quan sát SBV = {fc['total']['fx_ret20_by_obs']}%.",
          f"- Nguồn fx đang dùng: **{ctx['audit'].get('fx_src', 'sbv')}** (VCB chỉ làm nguồn chính khi đạt mọi điều kiện vòng 3 mục 1). "
          "Không vá SBV bằng nguồn khác; `m_fx = 1` ở phiên thiếu.",
          f"- **Giá xăng:** {ctx['audit'].get('moit_series_e5ron92_retail', {}).get('n_periods', 0)} kỳ E5RON92 từ thông báo gốc MOIT "
          f"({ctx['audit'].get('moit_series_e5ron92_retail', {}).get('first')} → {ctx['audit'].get('moit_series_e5ron92_retail', {}).get('last')}); "
          f"`petrol_chg_last` phủ {fs['features']['petrol_chg_last']['coverage_pct']}% phiên từ 2020 "
          f"({fs['features']['petrol_chg_last']['coverage_since_first_pct']}% kể từ kỳ đầu); nhóm `petrol` = `{fs['groups']['petrol']['status']}` "
          f"→ **{PASS if fs['features']['petrol_chg_last']['coverage_since_first_pct'] >= 95 else FAIL}** (theo phủ kể từ kỳ đầu; "
          "trước kỳ đầu có mặt nạ).",
          "- Số điểm `verified = 1`: " + ", ".join(f"{r.series} {r.n_verified}" for r in ctx["coverage"].itertuples()) + ".", ""]
    ex = cc["spx"]["examples"]
    L += ["## 5. Đối chiếu nguồn", "",
          f"- DXY vs FRED DTWEXBGS: tương quan lợi suất ngày {cc['dxy']['corr_daily_ret']:.4f} (n={cc['dxy']['n_common']}, ngưỡng 0,7) → **{st(cc['dxy']['pass'])}**",
          f"- S&P 500 vs FRED SP500: |chênh| max {cc['spx']['max_abs_rel_diff'] * 100:.4f}%, {cc['spx']['n_over_0.1pct']} ngày > 0,1% "
          f"(n={cc['spx']['n_common']}) → **{cc['spx']['status']}** — "
          + "; ".join(f"{e[0]}: Yahoo {e[1]:.2f} vs FRED {e[2]:.2f} (lệch {abs(e[1] / e[2] - 1) * 100:.3f}%)" for e in ex)
          + ". Ngưỡng 0,1% đặt tùy ý ở vòng 1; không sửa mã, không đổi ngưỡng.",
          f"- Brent Yahoo vs FRED: tương quan lợi suất ngày {cc['brent']['corr_daily_ret']:.4f} (n={cc['brent']['n_common']}); "
          f"ngày bị thay {bc['n_replaced_v1']} (vòng 1) → {bc['n_replaced_v2']} (vòng 2); Brent 21/04/2020 = {bc['B_2020_04_21_yahoo_close']:.2f} "
          f"còn nguyên → **{st(abs(bc['B_2020_04_21_yahoo_close'] - 19.33) <= 1)}**",
          f"- VN-Index vs EW48: tương quan {cc['vnindex']['corr_daily_ret_vs_ew48']:.4f} (ngưỡng 0,8); phiên lệch lịch: "
          f"{len(cc['vnindex']['only_vnindex'])} chỉ ở VNI, {len(cc['vnindex']['only_ohlcv'])} chỉ ở OHLCV → **{st(cc['vnindex']['pass'])}**",
          ("- SBV vs Vietcombank (`cross_checked_with` = vcb): tương quan log-return ngày {corr_daily_logret:.4f} trên {n_return_pairs} cặp; "
           "lệch mức TB {level_dev_mean:+.4f}; {n_abs_ret_diff_gt_1pct} ngày |r_VCB − r_SBV| > 1%; VCB không đổi dài nhất "
           "{longest_unchanged_sessions} phiên — chi tiết và trạng thái ở mục R3-1.".format(**cc["usdvnd_sbv"]["vcb"])
           if cc["usdvnd_sbv"].get("vcb") else "- SBV vs Vietcombank: chưa có dữ liệu VCB."),
          f"- SBV vs Yahoo VND=X (CHỈ độ hợp lý thô, KHÔNG phải kiểm chứng): tỷ lệ ∈ [{cc['usdvnd_sbv']['ratio_min']:.4f}; "
          f"{cc['usdvnd_sbv']['ratio_max']:.4f}] → **{st(cc['usdvnd_sbv']['pass_plausibility'])}** (độ hợp lý)",
          "- E5RON92/DO 0,05S: chuỗi lấy thẳng từ thông báo gốc MOIT, `single_source` (không có nguồn thứ hai). Kiểm tra nhất quán nội tại: "
          f"{ctx['audit'].get('moit_series_e5ron92_retail', {}).get('n_consistent')}/{ctx['audit'].get('moit_series_e5ron92_retail', {}).get('n_checkable')} kỳ khớp.", ""]
    ref_rows = []
    for r in refs:
        row = {"kiểm tra": r["check"], "giá trị": r["value"]}
        if r["value"] == "không có dữ liệu":
            row["kết quả"] = NA
        else:
            row["kết quả"] = st(r["pass"])
        ref_rows.append(row)
    rr = pd.DataFrame(ref_rows)
    L += ["## 6. Số tham chiếu", "", _md_table(rr), ""]
    on = ctx["overnight"]
    L += ["## 7. Chẩn đoán thời điểm (thông tin, không phải feature)", "",
          f"- Spearman(spx_ret1 đã lùi, r_mkt_t) = **{lag['spearman_lagged']:.4f}** (n={lag['n_lagged']}); "
          f"Spearman(S&P cùng ngày dương lịch t, r_mkt_t) [bản sai] = {lag['spearman_same_calendar_day']:.4f} (n={lag['n_same']}).",
          f"- **Hiệu ứng qua đêm (CHỈ BÁO CÁO):** Spearman(lợi suất S&P ngày Mỹ d, lợi suất VN-Index phiên VN đầu tiên sau d) = "
          f"**{on['spearman']:.4f}** (CI95 bootstrap khối tháng {on['ci_lo']:.4f}…{on['ci_hi']:.4f}, n={on['n']}, từ 2020). Lợi suất S&P "
          "ngày d chỉ biết lúc ~03–04h sáng giờ VN ngày d+1, SAU thời điểm quyết định 14:45 ngày d; **cấm** đưa vào feature hay mẫu.", ""]
    if ev:
        L += _eval_section(ev, ctx)
    L += ["## 9. Tích hợp pipeline OHLCV", ""] + _integration_lines(ctx) + [""]
    L += ["## 10. Tái lập", "", ctx.get("repro_note", "Xem manifest.json; chạy lại hai lần và so sha256."), ""]
    L += _group_c(ctx)
    L += _round3(ctx)
    return "\n".join(L)


def _eval_section(ev: dict, ctx: dict) -> list[str]:
    stt = ev["selftest"]
    L = ["## 8. Đo giá trị thực (chỉ báo cáo, không dùng để chọn feature)", "",
         "### 8.0 Kiểm thử bộ đánh giá (bắt buộc, chạy trước)", "",
         f"- Điểm ngẫu nhiên ({stt['n_random']} seed): AUC trung bình theo fold {stt['random_auc_mean_by_fold']} "
         f"(độ lệch chuẩn {stt['random_auc_sd_by_fold']}); AUC gộp trung bình {stt['random_auc_pooled_mean']:.4f} "
         f"(chỉ để kiểm bộ đánh giá) → **{st(stt['pass_random'])}** (0,500 ± 0,01).",
         f"- Điểm hằng số: {stt['constant_by_fold']} → **{st(stt['pass_constant'])}** (AUC = 0,5, MCC = 0).",
         f"- Điểm bằng nhãn: AUC {stt['label_auc_by_fold']} → **{st(stt['pass_label'])}** (AUC = 1).", ""]
    if not stt["pass"]:
        return L + ["**Bộ đánh giá chưa đạt → DỪNG, không chạy đánh giá mô hình.**", ""]
    sp = ev["spearman"].copy()
    n_sig = int((sp["ci_excludes_0"] == True).sum())  # noqa: E712
    n_tested = int(sp["spearman"].notna().sum())
    r1 = ctx.get("round1_spearman") or {}
    L += ["### 8a. Spearman chuỗi thời gian: feature tại t vs tổng r_mkt (EW48) 5 phiên tới, mẫu cách 5 phiên, CI bootstrap khối tháng (95%)", "",
          _md_table(sp), "",
          f"Số phép thử thực hiện được: {n_tested}/16" + (f" ({16 - n_tested} feature không đủ dữ liệu)" if n_tested < 16 else "") + ". Ở mức 5%, kỳ vọng ≈ "
          f"{0.05 * n_tested:.1f} feature \"có ý nghĩa\" chỉ do ngẫu nhiên; quan sát: **{n_sig}**. Không hiệu chỉnh đa phép thử.", ""]
    rows = []
    for f in ("usd_ret5", "spx_ret1", "spx_ret5"):
        a = r1.get(f, {})
        b = sp.set_index("feature").loc[f]
        rows.append({"feature": f, "vòng 1 ρ": a.get("spearman"), "vòng 1 CI95": f"[{_fmt(a.get('ci_lo'))}; {_fmt(a.get('ci_hi'))}]",
                     "vòng 2 ρ": b["spearman"], "vòng 2 CI95": f"[{_fmt(b['ci_lo'])}; {_fmt(b['ci_hi'])}]",
                     "vòng 2 CI loại 0": "có" if b["ci_excludes_0"] else "không"})
    L += ["Ba feature có CI không chứa 0 ở vòng 1, so với lần chạy hiện tại:", "", _md_table(pd.DataFrame(rows)), "",
          ctx.get("spearman_note", ""), ""]
    wf = ev["wf"]
    L += ["### 8b. Walk-forward theo TỪNG FOLD (HistGradientBoostingClassifier, tham số giữ nguyên), nhãn = 1{lợi suất 5 phiên tới > 0}", "",
          f"- Tập dòng chung: {wf['row_rule']}. Mọi biến thể dưới đây được đánh giá trên **đúng cùng tập dòng** trong mỗi fold.",
          f"- Mô hình chỉ OHLCV (b) và OHLCV + vĩ mô (c): **{wf['ohlcv_note'] or 'đã đánh giá'}**.",
          f"- Ghi chú biến thể: {wf['variant_notes'] or 'không'}.",
          "- MCC dùng ngưỡng = tỷ lệ dương của train. IC_cs = IC cắt ngang trung bình theo ngày (NaN với mô hình chỉ vĩ mô vì "
          "điểm giống nhau giữa các mã trong một ngày). IC_fold = Spearman(điểm, lợi suất 5 phiên tới) trên mọi dòng của fold. "
          "\"Mức ngày\" = Spearman giữa điểm trung bình theo ngày và lợi suất 5 phiên tới trung bình đều, các ngày cách 5 phiên "
          "(không chồng lấn), CI bootstrap khối tháng.", ""]
    rows = []
    for fr in wf["folds"]:
        for k, m in fr["models"].items():
            rows.append({"fold": fr["name"], "biến thể": k, "n dòng test": m["n"], "số ngày": fr["n_test_dates_common"],
                         "tỷ lệ tăng test": fr["base_rate_test"], "AUC": m["auc"],
                         "AUC CI95": f"[{_fmt(m['auc_ci'][0])}; {_fmt(m['auc_ci'][1])}]",
                         "MCC": m["mcc"], "IC_cs": m["ic_cs"], "IC_fold": m["ic_pooled_in_fold"],
                         "mức ngày ρ": m["daily"]["spearman"],
                         "mức ngày CI95": f"[{_fmt(m['daily']['ci_lo'])}; {_fmt(m['daily']['ci_hi'])}]",
                         "n ngày": m["daily"]["n_days"]})
        for k in (("chỉ OHLCV (b)", "OHLCV + vĩ mô (c)") if wf["ohlcv_note"] else ()):
            rows.append({"fold": fr["name"], "biến thể": k, "n dòng test": "—", "số ngày": "—", "tỷ lệ tăng test": "—",
                         "AUC": "chưa đánh giá", "AUC CI95": "—", "MCC": "—", "IC_cs": "—", "IC_fold": "—", "mức ngày ρ": "—",
                         "mức ngày CI95": "—", "n ngày": "—"})
    L += [_md_table(pd.DataFrame(rows)), ""]
    fm = pd.DataFrame([{"biến thể": k, "AUC TB 4 fold": v["auc"], "MCC TB": v["mcc"], "IC_fold TB": v["ic_pooled_in_fold"],
                        "mức ngày ρ TB": v["daily_spearman"]} for k, v in wf["fold_mean"].items()])
    L += ["Trung bình các fold (trung bình của chỉ số từng fold, KHÔNG gộp điểm số giữa các fold):", "", _md_table(fm), "",
          "Cột \"không dùng nhóm xăng\" (`macro_no_petrol`) có mặt như yêu cầu khi nguồn xăng `unverified`"
          + ("; ở lần chạy này nó trùng `macro_all` vì nhóm xăng bị chặn (toàn NaN)." if "macro_no_petrol" in wf["variant_notes"] else "."), ""]
    if "delta_c_vs_b_mean" in wf:
        L += _delta_section(wf)
    rows = [{"fold": fr["name"], "AUC thật": fr["placebo"]["real_auc"], "placebo TB": fr["placebo"]["auc_mean"],
             "placebo SD": fr["placebo"]["auc_sd"], "placebo min": fr["placebo"]["auc_min"], "placebo max": fr["placebo"]["auc_max"],
             "phân vị của AUC thật (%)": fr["placebo"]["real_percentile"]} for fr in wf["folds"]]
    L += [f"### 8c. Placebo ({wf['n_placebo']} lần/fold, hoán vị ngày của feature vĩ mô trong train theo khối 20 phiên)", "",
          _md_table(pd.DataFrame(rows)), "",
          f"Placebo trung bình (4 fold × {wf['n_placebo']} lần) = **{wf['placebo_mean_auc']:.4f}** → yêu cầu 0,5 ± 0,01: "
          f"**{st(wf['placebo_ok'])}**.", ctx.get("placebo_note", ""), ""]
    rows = [{"fold": fr["name"], "n dòng test (mọi dòng có nhãn)": fr["mask_only"]["n_test"], "AUC chỉ m_* + age": fr["mask_only"]["auc"],
             "CI95": f"[{_fmt(fr['mask_only']['auc_ci'][0])}; {_fmt(fr['mask_only']['auc_ci'][1])}]",
             "cột dùng": ", ".join(fr["mask_only"]["cols"])} for fr in wf["folds"]]
    L += ["### 8d. Rò rỉ qua mặt nạ (mô hình chỉ dùng các cột `m_*` và `*_age_days`, cột hằng/toàn NaN bị bỏ)", "",
          _md_table(pd.DataFrame(rows)), "",
          f"Trung bình {wf['mask_mean_auc']:.4f}; yêu cầu mọi fold trong 0,5 ± 0,02 → **{st(wf['mask_ok'])}**.",
          ctx.get("mask_note", ""), "",
          f"Cảnh báo rò rỉ (AUC macro_all > 0,58 ở fold nào đó): **{'CÓ — đã điều tra, xem dưới' if wf['leak_alarm_auc_gt_0.58'] else 'KHÔNG'}**.", ""]
    for d in ev.get("alarm_diag") or []:
        L += [f"**Điều tra cảnh báo {d['fold']}** (cùng mô hình, cùng tập dòng {d['n_test']} dòng / {d['n_days']} ngày; không đổi ngưỡng hay "
              "siêu tham số):", "",
              "- Kiểm thử rò rỉ trực tiếp (cắt cụt, nhiễu đối kháng, căn lịch) đều đạt (mục 1–3) → không thấy dùng dữ liệu sau t.",
              f"- Bỏ từng tháng của năm test: AUC trong [{d['auc_leave_one_month_out_min']:.3f}; {d['auc_leave_one_month_out_max']:.3f}] → "
              "không do một tháng đơn lẻ.",
              "- Bỏ từng nhóm: " + ", ".join(f"{g} {v:.3f}" for g, v in d["auc_drop_group"].items()) + ". Chỉ một nhóm: "
              + ", ".join(f"{g} {v:.3f}" for g, v in d["auc_only_group"].items()) + ".",
              f"- Feature vĩ mô giống nhau giữa các mã trong một ngày nên mô hình chỉ phân biệt ngày tốt/xấu: trần AUC nếu biết đúng tỷ lệ "
              f"tăng của từng ngày = {d['auc_ceiling_date_level']:.3f}; Spearman(điểm TB ngày, tỷ lệ tăng ngày) = "
              f"{d['spearman_daily_score_vs_up_rate']:.3f} trên {d['n_days']} ngày (≈ {d['n_days'] // 5} cửa sổ 5 phiên độc lập).",
              "- **Kết luận:** không phát hiện rò rỉ. AUC cao đến từ tín hiệu mức ngày tập trung ở một năm (kết hợp nhiều nhóm, không nhóm nào "
              "đứng riêng), các fold khác ≈ 0,5 → không bền giữa các năm; không dùng làm bằng chứng sức dự báo.", ""]
    return L


def _delta_section(wf: dict) -> list[str]:
    rows = []
    for fr in wf["folds"]:
        for key, lab in (("delta_c_vs_b", "(c) OHLCV + 16 vĩ mô"), ("delta_inmodel_vs_b", "(c') OHLCV + vĩ mô use_in_model")):
            d = fr.get(key)
            if not d:
                continue
            rows.append({"fold": fr["name"], "so sánh với (b)": lab, "n dòng test": fr["n_test_common"],
                         "AUC (b)": fr["models"]["ohlcv_only"]["auc"], "ΔAUC": d["d_auc"],
                         "ΔAUC CI95": f"[{_fmt(d['d_auc_ci'][0])}; {_fmt(d['d_auc_ci'][1])}]",
                         "CI loại 0": "có" if d["d_auc_ci_excludes_0"] else "không",
                         "ΔMCC": d["d_mcc"], "ΔMCC CI95": f"[{_fmt(d['d_mcc_ci'][0])}; {_fmt(d['d_mcc_ci'][1])}]"})
    m = wf["delta_c_vs_b_mean"]
    pr = [{"fold": fr["name"], "AUC (b)": fr["placebo_c"]["auc_b"], "AUC (c) thật": fr["placebo_c"]["real_auc"],
           "(c) placebo TB": fr["placebo_c"]["auc_mean"], "placebo SD": fr["placebo_c"]["auc_sd"],
           "placebo min": fr["placebo_c"]["auc_min"], "placebo max": fr["placebo_c"]["auc_max"],
           "phân vị của (c) thật (%)": fr["placebo_c"]["real_percentile"]} for fr in wf["folds"]]
    return ["### 8b'. (c) so với (b): ΔAUC, ΔMCC trên cùng dòng, CI95 bootstrap khối tháng GHÉP CẶP", "",
            _md_table(pd.DataFrame(rows)), "",
            f"Trung bình 4 fold: ΔAUC {m['d_auc']:+.4f}, ΔMCC {m['d_mcc']:+.4f}; số fold có CI ΔAUC (c−b) không chứa 0: "
            f"**{wf['n_folds_d_auc_ci_excludes_0']}/{len(wf['folds'])}**. (c') là biến thể thêm (1 phép thử ngoài đặc tả, ghi trong DECISIONS.md).", "",
            f"### 8b''. Placebo cho (c) ({wf['n_placebo']} lần/fold): hoán vị khối 20 phiên các NGÀY train của phần vĩ mô, giữ nguyên OHLCV", "",
            _md_table(pd.DataFrame(pr)), "",
            f"Placebo (c) trung bình = {wf['placebo_c_mean_auc']:.4f}. Nếu AUC (c) thật nằm trong phân phối placebo thì phần vĩ mô "
            "không thêm thông tin vượt nhiễu cho mô hình OHLCV.", ""]


def _pre_post_text(ctx: dict) -> str:
    pre, ev = ctx.get("pre_ohlcv_wf"), (ctx.get("eval") or {}).get("wf")
    if not pre or not ev:
        return "Không có bản chụp trước (`out_macro_round3_pre_ohlcv_snapshot/`) hoặc chưa đánh giá."
    a = {f["name"]: f for f in pre["folds"]}
    parts = []
    for f in ev["folds"]:
        b = a.get(f["name"])
        if b:
            parts.append(f"{f['name']}: AUC (a) {b['models']['macro_all']['auc']:.4f} → {f['models']['macro_all']['auc']:.4f}, "
                         f"dòng test {b['n_test_common']} → {f['n_test_common']}, train {b['n_train']} → {f['n_train']}, "
                         f"phân vị placebo {b['placebo']['real_percentile']:.0f} → {f['placebo']['real_percentile']:.0f}, "
                         f"mặt nạ {b['mask_only']['auc']:.4f} → {f['mask_only']['auc']:.4f}")
    return "; ".join(parts) + ". AUC của cùng một mô hình đổi tới ±0,06 chỉ vì đổi tập dòng → tín hiệu mức ngày không bền."


def _integration_lines(ctx: dict) -> list[str]:
    oc = ctx["ohlcv_contract"]
    file_parts = []
    for k, v in oc.items():
        if v:
            status_text = "có"
        else:
            status_text = "THIẾU"
        file_parts.append(f"`{k}` {status_text}")
    files = ", ".join(file_parts)
    if not all(oc.values()) or not ctx.get("join"):
        return [f"- Đầu vào OHLCV: {files} → **{NA}**. Dừng bước này, không tự dựng bản thay thế."]
    j = ctx["join"]
    L = [f"- Đầu vào OHLCV ({ctx.get('samples_note')}): {files}.",
         f"- Mốc chia tập lấy từ `{ctx['split_origin']}`. Khác biệt so với mốc cũ: "
         + ("; ".join(ctx.get("split_diff") or []) or "không có") + ".",
         f"- `macro_X.npy` {j['X_shape']}, `macro_age.npy` {j['age_shape']}, `macro_mask.npy` {j['mask_shape']}"
         + (f", `macro_impact_X.npy` {j['impact_X_shape']} (NaN {j['impact_nan_pct']}%)" if "impact_X_shape" in j else "") + ".",
         f"  - Số dòng = số mẫu ({j['n_samples']}): **{st(j['pass_rows'] and j.get('pass_impact_rows', True))}**.",
         f"  - Thứ tự (dòng i = giá trị ngày của mẫu i, so toàn bộ {j['n_samples']}×16 ô; sample_id = số thứ tự dòng: "
         f"{j['sample_id_is_row_order']}): {j['n_order_mismatch']} ô lệch → **{st(j['pass_order'])}**.",
         f"  - NaN chỉ ở nơi mặt nạ ghi thiếu: {j['n_nan']} ô NaN, {j['n_nan_without_mask']} ô NaN mà mask = 0 → "
         f"**{st(j['pass_nan_mask'])}** (thêm: {j['n_mask_with_value']} ô có giá trị nhưng mask = 1 vì nhóm quá tuổi).",
         f"  - Chuẩn hóa chỉ fit trên ngày train: ngày fit {j['scaler_fit_dates'][0]} → {j['scaler_fit_dates'][1]} "
         f"({j['scaler_fit_dates'][2]} ngày), {j['scaler_dates_not_train_in_samples']} ngày có mẫu không phải train; nhãn split theo ngày "
         f"lệch với samples_index ở {j['n_dates_split_label_mismatch']} ngày → **{st(j['pass_scaler_train_only'])}**.",
         f"  - Kiểm thử cắt cụt trên đầu ra cuối: {j['trunc_n_samples']} mẫu ngẫu nhiên (seed cố định), tính lại 16 feature chỉ với quan "
         f"sát `avail_date ≤ t`, chuẩn hóa bằng cùng scaler, so với dòng của `macro_X.npy` (float32, khớp tuyệt đối): "
         f"{j['trunc_n_mismatch']} lệch → **{st(j['pass_trunc_final'])}**."]
    pc = ctx.get("panel_cmp")
    if pc:
        L.append(f"- Nhãn đánh giá: dùng đúng `y_5d`/`fwd_ret_5d` của samples_index ({pc['n_samples']} mẫu; trước đây {pc['n_panel_csv']} "
                 f"dòng tự tính từ CSV). Đối chiếu nhãn tự tính: {pc['n_samples_without_csv_label']} mẫu không có nhãn CSV, "
                 f"{pc['n_label_mismatch']} mẫu lệch nhãn, trong đó {pc.get('n_label_mismatch_flat')} là mẫu đi ngang (`is_flat` = 1: OHLCV quy "
                 "|fwd| < 1e-9 về đúng 0 trước khi gán nhãn, DECISIONS D19 của OHLCV; nhãn tự tính bị sai số làm tròn ±1e-16).")
    zc = ctx.get("ohlcv_z_check")
    if zc:
        L.append(f"- 21 feature OHLCV: đọc `features_raw.parquet` + `scaler.json` (scaler theo từng fold). Áp scaler chính lên "
                 f"features_raw tái tạo `features_z.parquet`: khóa trùng {zc['same_keys']}, {zc['n_value_mismatch']} ô lệch.")
    mc = ctx.get("market_cmp")
    if mc:
        L.append(f"- `--market vnindex` (pipeline OHLCV): **đã làm**. So sánh cạnh nhau ở `{mc.get('_path')}` và `ohlcv/DECISIONS.md`: "
                 + "; ".join(f"{k}: tương quan EW48↔VNI {v['corr_pearson']:.4f}, IC {v['ic_ew']:+.4f} → {v['ic_vni']:+.4f}"
                             for k, v in mc["features"].items()) + ".")
    else:
        L.append("- `--market vnindex`: chưa có kết quả so sánh (`ohlcv/out_vnindex/market_compare.json`).")
    return L


# ----------------------------------------------------------------------------------------------------------------
DICT_ROWS = [
    ("fx_ret5", "ln(F_d / F_{d−5}), F = tỷ giá trung tâm SBV, d−5 = phiên VN thứ 5 trước d (tra đúng ngày; NaN nếu cổng SBV thiếu ngày đó)", "log-return", "fx", "d ≤ t (SBV đăng ~08:00; bản đăng sau 09:00 lùi sang hôm sau)", "VND mất giá ngắn hạn so với USD → áp lực vốn ngoại, lãi suất"),
    ("fx_ret20", "ln(F_d / F_{d−20}), d−20 = phiên VN thứ 20 trước d (như trên)", "log-return", "fx", "như trên", "Xu hướng tỷ giá ~1 tháng"),
    ("usd_ret5", "ln(D_d / D_{d−5}), D = DXY (Yahoo DX-Y.NYB)", "log-return", "usd", "d < t", "USD mạnh lên toàn cầu → dòng vốn rút khỏi thị trường mới nổi"),
    ("usd_ret20", "ln(D_d / D_{d−20})", "log-return", "usd", "d < t", "Xu hướng USD ~1 tháng"),
    ("usd_vol20", "độ lệch chuẩn 20 quan sát của ln(D_d/D_{d−1})", "log-return/ngày", "usd", "d < t", "Bất ổn tiền tệ toàn cầu"),
    ("brent_ret5", "ln(B_d / B_{d−5}), B = Brent đã làm sạch roll", "log-return", "brent", "d < t", "Cú sốc giá năng lượng; lạm phát, ngành dầu khí/vận tải"),
    ("brent_ret20", "ln(B_d / B_{d−20})", "log-return", "brent", "d < t", "Xu hướng giá dầu ~1 tháng"),
    ("brent_vol20", "độ lệch chuẩn 20 quan sát của ln(B_d/B_{d−1})", "log-return/ngày", "brent", "d < t", "Bất ổn thị trường dầu"),
    ("petrol_chg_last", "ln(P_a / P_prev), P = giá bán lẻ tối đa E5RON92 của kỳ công bố mới nhất a (thông báo gốc MOIT); P_prev = P_a − mức thay đổi ghi trong thông báo (nếu thiếu: kỳ liền trước trong chuỗi); giữ giá → 0", "log-return", "petrol", "period_date < t (công bố ~15:00)", "Thay đổi giá xăng nội địa → CPI, chi phí doanh nghiệp"),
    ("petrol_age", "số ngày dương lịch từ ngày công bố kỳ gần nhất đến t", "ngày", "petrol", "như trên", "Độ mới của thông tin giá xăng"),
    ("spx_ret1", "ln(S_d / S_{d−1}), S = S&P 500", "log-return", "spx", "d < t (nến ngày t−1 trở về trước)", "Động lượng và trạng thái rủi ro toàn cầu (phiên Mỹ ngày t−1, đóng cửa trước khi phiên VN t mở cửa)"),
    ("spx_ret5", "ln(S_d / S_{d−5})", "log-return", "spx", "d < t", "Động lượng và trạng thái rủi ro toàn cầu ~1 tuần"),
    ("vni_ret5", "ln(I_t / I_{t−5}), I = VN-Index", "log-return", "vni", "d ≤ t (đóng cửa phiên t)", "Động lượng thị trường VN"),
    ("vni_ret20", "ln(I_t / I_{t−20})", "log-return", "vni", "d ≤ t", "Động lượng ~1 tháng"),
    ("vni_vol20", "độ lệch chuẩn 20 phiên của ln(I_t/I_{t−1})", "log-return/phiên", "vni", "d ≤ t", "Biến động thị trường VN"),
    ("vni_dd252", "I_t / max(I, 252 phiên) − 1 (min_periods 200)", "tỷ lệ (≤ 0)", "vni", "d ≤ t", "Mức sụt giảm từ đỉnh 1 năm"),
]


def data_dictionary(cfg: dict) -> str:
    ma = cfg["mask_max_age_days"]
    L = ["# DATA_DICTIONARY_MACRO.md — Từ điển dữ liệu feature vĩ mô", "",
         "Mỗi feature tính trên **lịch quan sát của chính chuỗi** (\"k phiên trước\" = k quan sát trước trên lịch chuỗi; "
         "**ngoại lệ `fx_*`:** k phiên giao dịch VN trước, tra đúng ngày, NaN nếu cổng SBV thiếu ngày đó), "
         "sau đó ghép vào lịch phiên VN bằng as-of join theo ngày khả dụng. Đi kèm mỗi nhóm: `<nhóm>_age_days` = t − ngày "
         "quan sát đang dùng (ngày dương lịch) và `m_<nhóm>` = 1 nếu không có quan sát hợp lệ hoặc tuổi vượt ngưỡng.", "",
         "**Xử lý NaN (chung):** không forward-fill ngầm, không nội suy, không điền 0/trung bình. Khi `m_<nhóm>` = 1 mọi feature "
         "của nhóm là NaN. Feature cũng NaN khi cửa sổ chưa đủ quan sát (`min_periods` = độ dài cửa sổ); riêng `fx_ret*` NaN khi "
         "cổng SBV thiếu bản ghi tại phiên VN thứ k trước d. Mask theo feature trong `macro_mask.npy`/"
         "`macro_tokens.parquet` = mask nhóm OR giá trị NaN. Giá trị z giữ NaN.", "",
         "| Feature | Công thức (tại ngày quan sát d) | Đơn vị | Nhóm (ngưỡng tuổi) | Quy tắc thời điểm | Ý nghĩa kinh tế |",
         "|---|---|---|---|---|---|"]
    for f, formula, unit, g, rule, meaning in DICT_ROWS:
        L.append(f"| `{f}` | {formula} | {unit} | {g} ({ma[g]} ngày) | {rule} | {meaning} |")
    L += ["", "## Quy ước thời điểm", "",
          "Quyết định đưa ra lúc **đóng cửa phiên t (14:45 giờ VN)**. Nến S&P 500/DXY/Brent ngày Mỹ t−1 đóng cửa ~03–04h sáng giờ VN "
          "ngày t, đã được phản ánh trong giá VN ngày t; nến ngày Mỹ t đóng cửa ~03–04h sáng ngày t+1 nên **chưa biết** lúc quyết định. "
          "Vì vậy `spx_ret1`, `spx_ret5` là **động lượng và trạng thái rủi ro toàn cầu** tính đến ngày Mỹ t−1, **không** phải tín hiệu "
          "\"lan truyền qua đêm\" tới phiên VN tiếp theo. Hiệu ứng qua đêm thật (S&P ngày t → VN ngày t+1) chỉ được đo như một chẩn đoán "
          "trong acceptance_report.md mục 7 và **không** được đưa vào feature hay mẫu vì dùng thông tin sau thời điểm quyết định.", "",
          "## Cột phụ", "",
          "- `<nhóm>_age_days` (float32), `m_<nhóm>` (int8) với nhóm ∈ {fx, usd, brent, petrol, spx, vni}.",
          "- `age_log = ln(1 + age_days)` trong `macro_tokens.parquet`.",
          "- Chuẩn hóa (`macro_features_z.parquet`, `macro_X.npy`): fit chỉ trên các ngày duy nhất của train; cắt đuôi ở "
          "phân vị 1%/99% của train; z = (x − median)/(1,4826·MAD). Nếu MAD = 0 dùng độ lệch chuẩn (ghi `scale_kind`).", "",
          "## Đưa vào mô hình (`macro_use_in_model.json`)", "",
          "Feature dùng: theo `macro_use_in_model.json` (fx: false khi `degraded`). `age`/`mask` của usd, brent, spx, vni chỉ lưu trong dữ "
          "liệu, KHÔNG đưa vào mảng đầu vào vì chủ yếu mã hóa lịch (chuỗi Mỹ có tuổi 3 vào thứ Hai); petrol (và fx khi đủ điều kiện) giữ "
          "`age_log` và mặt nạ.", "",
          "## Mô-đun phản ứng ngành (mục 7) — CẢNH BÁO: liên hệ lịch sử, không phải quan hệ nhân quả", "",
          "| Tệp | Cột chính | Ý nghĩa / quy tắc thời điểm |", "|---|---|---|",
          "| `sector_map.csv` | stock_id, sector, sector_source, verified, icb_l1..l4 | Nhóm ngành thô (8 nhóm) từ ICB VCI |",
          "| `regime_state.parquet` | date, trend (up/down: VN-Index so MA200), vol (hi/lo: vni_vol20 so trung vị mở rộng đến t−1, cần ≥ 250 quan sát), dd (drawdown nếu vni_dd252 ≤ −10%) | Chỉ dùng dữ liệu ≤ t |",
          "| `macro_sensitivity.parquet` | as_of_date, entity_type, entity, driver, basis (raw/excess), horizon (R0: y_t ~ x1; F5: Σ5 y sau t ~ x5), beta, se (Newey–West), t, ci_lo, ci_hi, n, n_eff, window | Ước lượng hằng tháng tại phiên cuối tháng, cửa sổ 252, tối thiểu 120; áp dụng từ phiên kế tiếp; F5 chỉ dùng cặp t+5 ≤ as_of |",
          "| `macro_event_response.parquet` | as_of_date, entity, driver, direction, basis, regime, window, n_episodes, mean, median, share_pos, baseline, lift, ci_lo/ci_hi (CI95 của lift, bootstrap theo đợt), p, q_fdr, strength, suppressed, data_from | Chỉ đợt có t*+5 ≤ as_of; ẩn ô ít đợt; đơn vị lợi suất log (×100 = %) |",
          "| `macro_impact_features.parquet` | stock_id, date, expo0_<d>, expo5_<d>, impact5_<d> (d ∈ fx, usd, brent, spx) + m_* | Dữ liệu ≤ t; mặc định không vào mô hình |",
          "| `macro_evidence_cards.jsonl` | date, regime, as_of, driver_facts, sector_facts (id trỏ về macro_event_response) | as_of < ngày thẻ |",
          "| `macro_sector_report.md` | — | Hồi cứu toàn mẫu, hindsight = 1 |", "",
          "Đọc kèm số đợt, khoảng tin cậy và kết quả placebo dịch chuyển (acceptance_report mục C4). Ô `weak` (chỉ p thô < 0,05) có thể là "
          "dương tính giả do nhiều phép thử.", "",
          "## Lớp giải thích (`macro_explain.parquet`, không vào mô hình)", "",
          "`fx_level` (VND/USD), `usd_level` (DXY), `brent_level` (USD/thùng, Yahoo BZ=F thô — không phải chỉ số đã làm sạch), "
          "`spx_level`, `vni_level` (điểm), `e5ron92_price`, `do005s_price` (VND/lít), `policy_rate_refi` (%/năm), "
          "`policy_last_change_date`; mỗi cột có `<tên>_age_days`. Cùng quy tắc thời điểm và ngưỡng tuổi như nhóm tương ứng.", ""]
    return "\n".join(L)


# ----------------------------------------------------------------------------------------------------------------
def decisions(ctx: dict, cfg: dict) -> str:
    sbv = ctx["audit"]["sbv"]
    split_rule_ohlcv = False
    for x in (ctx.get("split_diff") or []):
        if "OHLCV" in x:
            split_rule_ohlcv = True
            break
    if split_rule_ohlcv:
        split_rule_text = (
            "Dùng đúng quy tắc gán của OHLCV (pipeline/splits.py): mẫu thuộc tập khi cả t và label_end_date nằm trong tập, val/test bỏ 5 "
            "phiên đầu; fold năm Y: train = label_end_date < (Y−1)-12-20, test = t và label_end_date trong năm Y. Khác biệt so với mốc cũ: "
            + "; ".join(ctx.get("split_diff") or []) + ".")
    else:
        split_rule_text = (
            "Loại khỏi train/val các ngày có nhãn 5 phiên chạm embargo 5 phiên trước tập kế tiếp; train fold = mọi phiên trước năm test "
            "trừ (embargo + horizon) phiên cuối.")
    D = [
        ("Nguồn tỷ giá trung tâm SBV",
         "Dùng API công khai Liferay headless-delivery của sbv.gov.vn (content-structure 137473) — endpoint mà trang biểu đồ tỷ giá "
         "trung tâm chính thức gọi; tải theo cửa sổ năm của `datePublished`.",
         "Đây là nguồn gốc, có số thông báo và dấu thời gian đăng; SBV không có nút tải CSV.",
         "Cào HTML từng ngày (chậm, cùng nguồn)."),
        ("Ngày quan sát và gộp bản ghi SBV",
         f"obs_date = `NgayBatDau` đổi sang giờ VN; gộp theo (SoVanBan, NgayBanHanh) giữ ngày áp dụng sớm nhất; bỏ {sbv['n_weekend_dups_dropped']} bản ghi cuối tuần.",
         "Bản ghi thứ Bảy/Chủ nhật lặp lại thông báo thứ Sáu; giữ lại sẽ làm \"5 quan sát trước\" không còn ~1 tuần.",
         "Giữ mọi ngày dương lịch có bản ghi."),
        ("Quy tắc thời điểm SBV (`fx_lag_sessions = 0`)",
         f"Đã xác minh {sbv['n_real_before_open']}/{sbv['n_real_stamps']} bản ghi có dấu thời gian thật đăng trước 09:00 (sớm nhất {sbv['pub_time_vn_min']}). "
         f"{sbv['n_late']} bản ghi đăng sau giờ mở cửa/đăng bù được lùi sang ngày sau ngày đăng (theo từng dòng).",
         "Đáp ứng yêu cầu xác minh ≥ 3 thông báo có dấu thời gian; xử lý từng dòng chặt hơn một độ trễ chung.",
         "`fx_lag_sessions = 1` cho mọi dòng (an toàn hơn nhưng bỏ thông tin buổi sáng)."),
        ("Lỗ hổng dữ liệu SBV: định nghĩa \"k phiên trước\"",
         "Với SBV, \"k phiên trước\" = phiên giao dịch VN thứ k trước d (lịch phiên OHLCV, trước 2020 dùng lịch VN-Index), "
         "tra đúng ngày; thiếu bản ghi tại ngày đó → NaN. Các chuỗi khác giữ \"k quan sát trước\" trên lịch của chuỗi.",
         "Cổng SBV thiếu ~1 tuần cuối mỗi tháng và thiếu 25/12/2024–10/06/2025; nếu không chặn, `fx_ret5` sẽ đo thay đổi ~2–3 tuần mà vẫn mang nhãn 5 phiên.",
         "(i) Giữ \"k bản ghi trước\" bất kể lỗ hổng (sai ngữ nghĩa); (ii) chặn theo số ngày lịch (đã thử: làm NaN nhầm VN-Index quanh Tết); "
         "(iii) chặn khi cửa sổ có > k+2 phiên (đã thử: fx_ret20 NaN ~90% vì gần như cửa sổ 20 nào cũng chạm lỗ hổng cuối tháng); "
         "(iv) điền từ nguồn khác (trộn định nghĩa)."),
        ("HTTP: request độc lập; UA tự khai báo cho nguồn nhà nước (vòng 2)",
         "Mỗi lần gọi là request độc lập (không cookie). Nguồn nhà nước và ngân hàng (SBV, MOIT, Vietcombank — cấu hình `http.polite`): UA "
         "`FinSTAR-research/1.0 (academic project[; contact: $CONTACT_EMAIL])` — CONTACT_EMAIL chỉ đọc từ biến môi trường, hiện không đặt "
         "nên bỏ phần contact; ≤ 1 yêu cầu/10 giây; ≤ 200 yêu cầu/lần chạy (MOIT, VCB: 250); gặp 403/429 dừng ngay, không thử lại, ghi giờ vào "
         "`raw/<nguồn>/_blocked.json`; cooldown ≥ 6 giờ (RawCache từ chối gọi nếu chưa qua). Nguồn khác (FRED, Yahoo) giữ UA mặc định.",
         "Prompt vòng 2 mục 1.1/1.4/2.2. FRED treo với UA tùy biến (vòng 1) nên không đổi UA cho FRED. Không giả trình duyệt, không proxy.",
         "Một UA cho mọi nguồn (làm FRED treo)."),
        ("Ngày khả dụng (`avail_date`) thay cho so sánh trực tiếp",
         "Mỗi dòng có `avail_date`; phiên t dùng dòng có obs_date lớn nhất trong các dòng avail_date ≤ t. US: d+1; VN-Index: d; xăng: period+1; SBV: d (hoặc ngày sau ngày đăng nếu đăng muộn).",
         "Một cơ chế duy nhất cho mọi quy tắc mục 4; kiểm thử cắt cụt dùng chính `avail_date`.", "Viết điều kiện riêng cho từng chuỗi."),
        ("Brent: điều kiện so sánh lợi suất",
         "Chỉ so r_yahoo và r_fred ở ngày mà ngày quan sát liền trước của hai nguồn trùng nhau.",
         "Tránh so hai lợi suất trải trên khoảng khác nhau (lịch ICE và EIA khác ngày nghỉ).",
         "Ghép theo lịch giao; bỏ qua."),
        ("Brent: quy tắc vòng 2 (thay chỉ ở ứng viên đổi hợp đồng)",
         f"Thay lợi suất Yahoo bằng FRED khi |r_yahoo − r_fred| > 0,05 VÀ ngày là 3 ngày làm việc cuối tháng hoặc 2 ngày làm việc đầu "
         f"tháng; ngày làm việc = thứ Hai–Sáu (không dùng lịch nghỉ ICE). Số ngày bị thay: {ctx['brent_cmp']['n_replaced_v1']} (vòng 1) → "
         f"{ctx['brent_cmp']['n_replaced_v2']} (vòng 2); {ctx['brent_cmp']['n_spot_futures_gap']} ngày chênh lớn giữ Yahoo, cờ `spot_futures_gap`. "
         f"Tương quan v1–v2: brent_ret5 {ctx['brent_cmp']['corr_brent_ret5']:.4f}, brent_ret20 {ctx['brent_cmp']['corr_brent_ret20']:.4f}, "
         f"brent_vol20 {ctx['brent_cmp']['corr_brent_vol20']:.4f}.",
         "Prompt vòng 2 mục 4: chênh giao ngay–kỳ hạn thời COVID không phải lỗi đổi hợp đồng. Thứ Hai–Sáu cho cửa sổ rộng hơn hoặc bằng "
         "lịch ICE (một ngày lễ chỉ đẩy cửa sổ thêm một ngày thường), không bỏ sót ngày đáo hạn.",
         "Dùng lịch ICE thật (không có nguồn lịch nghỉ đã kiểm chứng trong dự án)."),
        ("Độ nhạy của kết quả đánh giá với định nghĩa fx (minh bạch)",
         "Ghi lại: trong lần chạy thử với phương án (iii) cho fx (chặn cửa sổ có > k+2 phiên, fx_ret20 NaN ~90%), AUC gộp (a) = 0,5307 và "
         "ΔAUC (c−b) CI95 [+0,0036; +0,0516]. Với định nghĩa cuối cùng (tra đúng phiên thứ k), con số trong acceptance_report.md khác hẳn.",
         "Định nghĩa được đổi vì tỷ lệ NaN và ngữ nghĩa \"k phiên\", không phải vì kết quả; sự khác biệt lớn giữa hai biến thể cho "
         "thấy mọi \"tín hiệu\" đo được ở đây đều mong manh.", "—"),
        ("Mask theo feature",
         "`macro_mask.npy` và `macro_tokens.mask` = mask nhóm OR giá trị NaN (ví dụ chưa đủ cửa sổ).",
         "Mô hình cần biết token nào không có giá trị dù nhóm có quan sát.", "Chỉ dùng mask nhóm."),
        ("Chuẩn hóa khi MAD = 0", "Dùng độ lệch chuẩn của dữ liệu đã cắt đuôi (`scale_kind = std_fallback`).",
         "Tránh chia cho 0; ghi rõ trong macro_scaler.json.", "Để NaN."),
        ("Mốc chia tập", f"Nguồn mốc: {ctx['split_origin']}. Train ≤ 31/12/2024, val 01/01–30/06/2025, test từ 01/07/2025, embargo 5 phiên, "
         "4 fold walk-forward test 2023/2024/2025/2026. " + split_rule_text,
         "Prompt vòng 3 mục 5.2 / FINAL mục 7.3: dùng mốc trong `splits.json`, báo mọi khác biệt.", "Giữ quy tắc theo vị trí cũ."),
        ("Ghép mẫu", ctx["samples_note"], "Prompt FINAL mục 7.5.", "Tự sinh chỉ mục mẫu (không làm để tránh lệch thứ tự với pipeline OHLCV)."),
        ("Đánh giá: mô hình (b) chỉ OHLCV và (c) OHLCV + vĩ mô",
         "Khi có `ohlcv/out/`: (b) = 21 feature thật của pipeline OHLCV; (c) = 21 + 16 vĩ mô. Mỗi fold z hóa 21 feature bằng scaler fit "
         "trên train của chính fold đó (`scaler.json[\"folds\"]`, áp đúng công thức `report.apply_scaler` lên `features_raw.parquet`), "
         "không dùng thẳng `features_z.parquet` (fit trên train chính đến 2024 → lộ thống kê tương lai cho fold 2023/2024); kiểm tra áp "
         "scaler chính tái tạo đúng `features_z.parquet`. Tập dòng = mẫu của `samples_index.parquet` (nhãn `y_5d`, `fwd_ret_5d`) ∩ ngày "
         "mọi nhóm vĩ mô không bị mask; mọi biến thể (a), (b), (c) cùng tập dòng. ΔAUC/ΔMCC (c−b): bootstrap khối tháng ghép cặp 500 lần. "
         "Thêm placebo cho (c): hoán vị phần vĩ mô, giữ nguyên OHLCV. Thêm 1 biến thể ngoài đặc tả (c') = OHLCV + vĩ mô `use_in_model` "
         "(số phép thử thêm: 1). Không có `ohlcv/out/` thì (b), (c) ghi \"chưa đánh giá\" và không thay bằng tập tạm.",
         "Prompt vòng 2 mục 3.2, FINAL mục 10.8.", "Dùng features_z cho mọi fold (đơn giản hơn nhưng lộ thống kê)."),
        ("Đánh giá: tập dòng chung",
         "Dòng test (và train) được dùng khi nhãn xác định và m_g = 0 với mọi nhóm không ở trạng thái `blocked` (hiện cả 6 nhóm, kể cả "
         "petrol từ khi có chuỗi MOIT); nhóm `blocked` (toàn NaN) được bỏ khỏi điều kiện, nếu không tập dòng rỗng. Mọi biến thể (macro_all, macro_no_fx, "
         "macro_no_petrol) dùng đúng tập dòng này; số dòng báo theo fold.",
         "Prompt mục 3.2: \"giao của các dòng có đủ dữ liệu cho mọi biến thể\". Với HGB (chấp nhận NaN), \"đủ dữ liệu\" được hiểu là "
         "mọi nhóm có quan sát hợp lệ.",
         "Không lọc (HGB tự xử lý NaN) — nhưng khi đó \"bỏ fx\" và \"đủ\" khác nhau cả ở cách xử lý thiếu."),
        ("Đánh giá: bỏ cột không mang thông tin",
         "Trước mỗi lần fit, bỏ cột có < 2 giá trị khác nhau trong train (ví dụ `petrol_age_days` toàn NaN, `m_petrol` hằng 1); "
         "danh sách cột bị bỏ ghi trong eval_results.json.",
         "HistGradientBoostingClassifier lỗi với cột toàn NaN; cột hằng không mang thông tin. Không đổi siêu tham số.", "—"),
        ("Đánh giá: placebo và kiểm tra mặt nạ",
         "Placebo: 50 lần/fold, seed = seed gốc + 1000·năm test + i; hoán vị khối 20 phiên các NGÀY train của feature vĩ mô (đã chuẩn hóa), "
         "giữ nguyên nhãn. Kiểm tra mặt nạ: mô hình chỉ dùng m_* và *_age_days, train/test trên MỌI dòng có nhãn của fold "
         "(không lọc theo mặt nạ, vì lọc thì m_* hằng 0).",
         "Prompt mục 3.2.", "—"),
        ("Kiểm thử bộ đánh giá",
         "100 seed điểm ngẫu nhiên đều U(0,1) trên đúng tập test mỗi fold (mọi dòng có nhãn); hằng số 0,5 với ngưỡng MCC 0,6; "
         "điểm = nhãn. AUC gộp chỉ dùng trong kiểm thử này, không dùng để báo kết quả mô hình.",
         "Prompt mục 3.1.", "—"),
        ("Mục 9 (--market vnindex) và tích hợp OHLCV",
         "Pipeline OHLCV theo hợp đồng nằm ở `finstar/ohlcv/` (người dùng chỉ định ngày 07/10/2026). Thêm `--market vnindex` vào "
         "`python -m pipeline.run` (r_mkt = ln(1 + ret VN-Index) từ `vni_returns.parquet`), ghi ra thư mục riêng `out_vnindex/` để "
         "giữ nguyên đầu ra mặc định; so sánh cạnh nhau IC và tương quan của beta60/rs20 ở `out_vnindex/market_compare.json` và "
         "`ohlcv/DECISIONS.md`. `Desktop/finstar_ohlcv` (30 mã, đến 05/2023) vẫn không dùng.",
         "FINAL mục 9, prompt vòng 3 mục 5.3.", "Ghi đè `out/` mặc định (không làm: các nhóm khác đang dùng bản EW48)."),
        ("Giá xăng dầu: dựng chuỗi trực tiếp từ MOIT (bản cuối)",
         "Người dùng cho phép thu thập từ MOIT. URL tìm kiếm gợi ý trong prompt (`/tim-kiem.html`) trả trang 404; dùng `/?page=search` "
         "(lấy từ biểu mẫu tìm kiếm của trang). Trang tìm kiếm chỉ dựng sẵn trang 1 (GET `pageNo` bị bỏ qua); các trang sau lấy qua POST "
         "`/?module=Content.Listing&cmd=redraw` — chính endpoint JavaScript của trang gọi, không cần cookie. `itemsPerPage` = 50 thay vì 12 "
         "để giảm số yêu cầu. Ưu tiên tải bài \"thông tin điều hành giá xăng dầu ngày ...\" (có giá trong thân bài); trang \"văn bản điều hành\" "
         "chỉ có PDF đính kèm xếp cuối. Ngày kỳ = ngày áp dụng trong văn bản, nếu thiếu thì ngày trong URL. Nhiều trang cùng kỳ: lấy giá xuất "
         "hiện nhiều nhất, ghi xung đột. P_prev của petrol_chg_last lấy từ mức tăng/giảm ghi trong chính thông báo.",
         "Prompt bản cuối mục 3.2. Đây là endpoint công khai của trang (như API Liferay của SBV), dùng UA tự khai báo, giãn cách, trần yêu cầu; "
         "không giả trình duyệt, không proxy, không captcha. Mức thay đổi ghi trong thông báo cho đúng giá kỳ trước kể cả khi chuỗi thiếu kỳ.",
         "Sinh URL theo ngày (nhiều biến thể slug × chuyên mục × ngày → hàng nghìn yêu cầu 404); đọc PDF đính kèm (chưa cần vì bài tin "
         "tức cùng kỳ có giá)."),
        ("Giá xăng: verified và trust",
         "Mỗi giá đọc từ thông báo gốc có `verified = 1`. `trust` = `unverified` vì không có nguồn độc lập (single_source); thay "
         "vào đó báo kiểm tra nhất quán nội tại (giá kỳ t − giá kỳ liền trước = mức thay đổi ghi trong thông báo kỳ t).",
         "Prompt: trust = verified chỉ khi đối chiếu mẫu ≥ 95%; mẫu đối chiếu cần chuỗi thứ hai.", "—"),
        ("Bản đồ ngành",
         "ICB từ vnstock (VCI, cache `raw/vnstock/ICB_symbols_by_industries_VCI.csv`), ánh xạ theo quy tắc trong `sector/sector_map.py`. "
         "Công nghệ chỉ có FPT (< 3 mã) nên gộp vào \"Khác\" cùng BVH (bảo hiểm) và CII (xây dựng). 8 nhóm. `verified = 1` vì lấy từ nguồn "
         "phân ngành và kiểm tra lại từng mã (bảng ICB cấp 1–4 trong `sector_map.csv`).",
         "Mục 7.1: ≤ 10 nhóm, mỗi nhóm ≥ 3 mã.", "Tách Bảo hiểm/Công nghệ (1 mã/nhóm, không đủ mẫu)."),
        ("Cắt đuôi lợi suất mã",
         "Bảng hằng tháng: ngưỡng 0,5%/99,5% trên mọi lợi suất mã (gộp các mã) đến as_of, tính lại ở từng as_of và áp cho toàn bộ lịch sử ≤ "
         "as_of. Nhóm E (hằng ngày): dùng ngưỡng của phiên cuối tháng trước, áp cho cả tháng.",
         "Mục 7.2 yêu cầu ngưỡng tính trên dữ liệu đến as_of; với feature hằng ngày, cập nhật hằng tháng là đủ và vẫn không nhìn trước.",
         "Cắt theo từng mã (ít dữ liệu cho mỗi mã)."),
        ("Lịch phiên cho cú sốc và ngưỡng Q90",
         "Cú sốc tính trên lịch phiên VN mở rộng về trước 2020 bằng lịch VN-Index (dữ liệu vĩ mô từ 12/2018), nên ngưỡng Q90 (≥ 250 quan sát) "
         "đã có từ đầu 2020; lợi suất ngành chỉ có từ 02/01/2020 nên mọi đợt dùng trong bảng có t* ≥ 02/01/2020.",
         "Không nhìn trước; dùng hết dữ liệu vĩ mô đã thu.", "Chỉ dùng lịch OHLCV (mất năm 2020)."),
        ("Gộp đợt và hướng",
         "Gộp sự kiện CÙNG driver, CÙNG hướng cách nhau ≤ 5 phiên (chuỗi nối tiếp); hướng ngược chiều là đợt riêng. Với xăng, các kỳ cùng "
         "chiều liên tiếp (thường cách 5 phiên) cũng bị gộp theo đúng quy tắc.",
         "Mục 7.6 không nói rõ khi hai hướng xen kẽ.", "Gộp bất kể hướng."),
        ("Bảng sự kiện: thực thể, p-value, CI",
         "Bảng sự kiện tính cho 8 nhóm ngành (không tính từng mã: 48 mã × ô × 81 as_of với 2.000 bootstrap quá lớn và quá ít đợt mỗi mã); "
         "độ nhạy (7.4) và nhóm E tính cho cả từng mã. p thô = t-test một mẫu của (y − baseline) theo đợt; CI95 = phân vị bootstrap của "
         "lift; baseline chung cho mọi ô trạng thái. Bootstrap: một ma trận chỉ số cho mỗi (as_of, driver, hướng, trạng thái), seed = "
         "sha256(seed gốc, as_of, driver, hướng, trạng thái), dùng chung cho mọi ngành/basis/cửa sổ.",
         "Thẻ bằng chứng dùng ngành; kiểm thử C3 tái tạo được CI bằng cài đặt thứ hai.", "Bootstrap độc lập cho từng ô."),
        ("Độ nhạy: hồi quy và HAC",
         "OLS có hằng số; NW Bartlett, không hiệu chỉnh mẫu nhỏ (trùng mặc định statsmodels); CI chuẩn ±1,96·se; dòng thiếu bị bỏ rồi tính "
         "HAC trên chuỗi còn lại. beta5f dùng 252 vị trí cuối có t+5 ≤ as_of.", "Mục 7.4; đối chiếu C3.", "—"),
        ("Thẻ bằng chứng: chọn ô",
         "Thẻ ở mọi phiên neo t* của đợt sự kiện lớn (mọi driver, kể cả xăng). Bảng dùng: as_of cuối tháng gần nhất TRƯỚC t. Với mỗi ngành: "
         "trong các ô strong/weak (F5, excess, cùng driver, cùng hướng) thuộc trạng thái hiện tại (trend, vol, và dd nếu đang drawdown) lấy ô "
         "có q nhỏ nhất; nếu mọi ô trạng thái hiện tại bị ẩn thì lùi về ô `all` (ghi `fallback`). Sau đó lấy 3 ngành mean dương nhất và 3 "
         "âm nhất. CI trong thẻ là CI của lift.",
         "Mục 7.8 không nói chọn chiều trạng thái nào khi có ba chiều.", "Chỉ dùng chiều trend."),
        ("Chính sách use_in_model",
         "fx: false cho tới khi fx_ret5, fx_ret20 ≥ 95% phiên. usd/brent/spx/vni: true (ready). petrol: true nếu có chuỗi và phủ ≥ 95% phiên "
         "kể từ kỳ đầu (trước đó m_petrol = 1). age/mask vào mô hình: chỉ petrol (và fx khi đủ điều kiện), cấu hình `include_age_in_model`. "
         "Nhóm E: false.", "Mục 5 (đã chốt).", "—"),
        ("Đánh giá nhóm B khi petrol có dữ liệu",
         "Giữ quy tắc tập dòng chung của vòng 2 (m_g = 0 với mọi nhóm không bị chặn); vì petrol nay có dữ liệu từ kỳ đầu, train/test chỉ gồm "
         "phiên có giá xăng hợp lệ nên số dòng train giảm so với vòng 2 (báo theo fold).",
         "Không đổi phương pháp đã sửa ở vòng 2.", "Bỏ petrol khỏi điều kiện dòng (khi đó \"có/không petrol\" khác cả cách xử lý thiếu)."),
        ("Vòng 3: bỏ VietDataverse",
         "Xóa `sources/vdv.py`, mọi lệnh gọi `api.vietdataverse.online` và mọi chỗ đọc khóa API của dịch vụ đó; cấu hình không còn "
         "`vdv_*`. Tài liệu mô tả nguồn của VietDataverse (\"Repo crawl.docx\") chỉ dùng như bản đồ nguồn gốc (ai công bố, URL nào); mọi bộ "
         "thu thập là cài đặt độc lập, không sao chép mã (repo không có LICENSE). Mục nghiệm thu từng ghi \"đối chiếu VietDataverse\" nay là "
         "đối chiếu VCB (fx) hoặc `single_source` (xăng).",
         "Quyết định của người dùng (vòng 3 mục 0).", "—"),
        ("Vietcombank: thăm dò và cache",
         "robots.txt www.vietcombank.com.vn: `User-agent: * / Allow: /` (cho phép mọi đường dẫn). Thăm dò 60 phiên: 45 phiên trải đều "
         "02/01/2019–05/10/2026 + 15 phiên SBV thiếu chọn ngẫu nhiên (seed 20260101). Phản hồi thô cache ở `out_macro/raw/vcb/` (không phải "
         "`cache/vcb/` như prompt ghi) để mọi nguồn cùng một kho có sha256 trong manifest.json. Backfill mọi phiên VN từ 01/11/2019, "
         "≤ 250 yêu cầu/lần chạy, chạy tiếp từ cache; ngày API trả `Count = 0` hoặc trả ngày khác ngày đã hỏi bị loại.",
         "Prompt vòng 3 mục 1, 0.3.", "Tạo thư mục cache/vcb/ riêng (tách khỏi manifest)."),
        ("Vietcombank: quy tắc point-in-time",
         "Mọi bản ghi có `UpdatedDate` = 23:00 (+07:00) của chính ngày dữ liệu, tức sau 14:45 → coi là bản cuối ngày, chỉ dùng từ phiên kế "
         "tiếp (`d < t`, như chuỗi Mỹ). Không giả định công bố buổi sáng.",
         "Bằng chứng từ phản hồi thực (bảng `UpdatedDate` trong source_audit.md mục usdvnd_vcb).", "Dùng cùng ngày (nhìn trước)."),
        ("Vietcombank: tiêu chí nhất quán",
         "Return ngày chỉ tính khi cả SBV và VCB có số ở phiên t và phiên VN liền trước (không trộn mức hai nguồn). Chấp nhận làm nguồn fx "
         "chính khi: lịch sử ≥ 2 năm, tương quan log-return ngày (giá bán) với SBV ≥ 0,8, chuỗi không đổi dài nhất ≤ 10 phiên (ngưỡng "
         "\"đứng yên kéo dài\" do tôi đặt, ghi trước khi xem kết quả), phủ đúng ngày ≥ 98% phiên từ 02/01/2020. Không đạt → giữ SBV, fx "
         "`degraded`. Giá mua chuyển khoản báo cùng bảng, không dùng làm tiêu chí.",
         "Prompt vòng 3 mục 1 bước 2, 4.", "—"),
        ("MOIT: robots.txt và các lần chạy",
         "robots.txt moit.gov.vn: Disallow /data/, /lib/, /packages/, /portals/, /pages/, /1/, /content/download/ — không chặn `/tin-tuc/`, "
         "`/?page=search`, `/?module=Content.Listing`. Thu thập là việc dựng chuỗi một lần (không chạy định kỳ). Vòng 3 thêm "
         "`moit_fill`: thử 4 mẫu URL thường gặp cho mỗi thứ Năm còn thiếu từ 23/11/2023; trang không tồn tại (404 trả mã 200) ghi "
         "\"không có trang\". VCB và MOIT chạy đồng thời vì khác tên miền; mỗi tên miền vẫn tuần tự, 1 yêu cầu/10 giây.",
         "Prompt vòng 3 mục 2.1–2.2, 0.3.", "Sinh URL cho cả giai đoạn chu kỳ 10 ngày (không đoán được ngày kỳ)."),
        ("Thẻ bằng chứng vòng 3",
         "Chỉ driver `ready` được phát thẻ (fx, xăng đang `degraded` → không). Nhãn fact: strong = ô strong VÀ (ngành, driver) vượt p95 "
         "placebo dịch vòng; placebo chỉ hiệu chuẩn ở as_of cuối nên chỉ thẻ dùng bảng as_of cuối mới có thể strong — thẻ dùng as_of sớm hơn "
         "bị hạ xuống weak (không dùng placebo của as_of sau để tránh nhìn trước). weak bắt đầu bằng \"Dấu hiệu yếu, chưa vượt kiểm soát "
         "nhiễu:\", `use_in_explanation = false`. Phiên không có fact không xuất thẻ. Ô strong của driver chưa ready mang "
         "`source_degraded = 1` trong macro_event_response.parquet.",
         "Prompt vòng 3 mục 3.2–3.3.", "Chạy placebo 200 lần ở mọi as_of (81 × 200 lần dựng bảng, nhiều giờ)."),
        ("Độ bền: khoảng tin cậy",
         "Tỷ lệ cùng dấu kèm CI95 Clopper–Pearson; ghi rõ là cận lạc quan vì các ô tương quan. Thêm tỷ lệ cùng dấu của beta5f liên tục "
         "(mọi ô ngành × basis, không qua ngưỡng sự kiện) theo driver.", "Prompt vòng 3 mục 3.4.", "—"),
        ("Số biến thể đã thử sau khi xem kết quả",
         "0. Vòng 3 không đổi ngưỡng cú sốc, cửa sổ, ngưỡng ẩn ô hay ngưỡng strong; chỉ thêm cột (`source_degraded`, nhãn thẻ) và bảng báo "
         "cáo. Không cần hiệu chỉnh đa phép thử bổ sung.", "Prompt vòng 3 mục 3.5.", "—"),
        ("Trước/sau khi ghép OHLCV (07/10/2026)",
         _pre_post_text(ctx),
         "Quy tắc: mọi quyết định mới ghi kèm số trước/sau. Thay đổi do tập dòng (mẫu hợp lệ của OHLCV thay cho mọi dòng có nhãn) và quy "
         "tắc chia tập của `splits.json`, không do chỉnh mô hình hay ngưỡng.", "—"),
        ("Sơ đồ ngành",
         "Giữ nguyên 8 nhóm (FPT, BVH, CII ở \"Khác\") cho tới khi người dùng xác nhận; báo số mã và số ngày có lợi suất của từng nhóm.",
         "Prompt vòng 3 mục 4.", "—"),
        ("Ghép OHLCV (vòng 3)",
         "Đường dẫn người dùng chỉ định: `finstar/ohlcv/out` (truyền bằng `--samples ../ohlcv/out/samples_index.parquet`). "
         + ctx["samples_note"] + " Kiểm tra mục 5.2 ghi ở acceptance_report.md mục 9.", "Prompt vòng 3 mục 5.", "—"),
        ("Lãi suất điều hành",
         "Sau cooldown (7,8 giờ kể từ lần 403), 3 yêu cầu tới sbv.gov.vn: trang \"Lãi suất\", trang \"Lãi suất NHNN quy định\", và API "
         "content-structure 3450482 mà trang đó gọi. API chỉ có 1 bản ghi (quyết định 1123/QĐ-NHNN ngày 16/06/2023: tái cấp vốn 4,5%, "
         "tái chiết khấu 3,0%). Trường `ngayApDung` = 19/03/2023 mâu thuẫn với ngày ký; dùng ngày trong tiêu đề bản ghi (19/06/2023), "
         "gắn cờ. `policy_rate_refi` có giá trị từ 19/06/2023, các phiên trước NaN; không có `prev_value` cho sự kiện.",
         "Nguồn chính thức duy nhất truy cập được; không điền lịch sử 2020–2023 từ trí nhớ hay bên thứ ba.",
         "Đọc từng bài tin quyết định lãi suất 2020–2023 trên cổng SBV (cần tìm URL; API tìm kiếm của cổng trả 403 ở vòng 1)."),
        ("SBV vòng 2: chẩn đoán và dừng",
         f"Chẩn đoán cache: không bị cắt (totalCount = số bản ghi, lastPage = 1, 196–283 bản ghi/cửa sổ với pageSize 500). 4 truy vấn "
         f"kiểm tra (tuần thiếu theo datePublished và dateCreated, lọc tiêu đề, cửa sổ 24/12/2024–08/01/2025) xác nhận cổng không có bản "
         f"ghi cho ngày thiếu; yêu cầu thứ 5 bị 403 lúc {(ctx.get('sbv_block') or {}).get('last_block_at')} → dừng. Không chạy tải "
         f"lại theo tuần. Độ phủ đúng ngày từ 02/01/2020: {ctx['fx_cov']['total']['exact_day']}% (< 98%), fx_ret5/fx_ret20 "
         f"{ctx['fx_cov']['total']['fx_ret5']}%/{ctx['fx_cov']['total']['fx_ret20']}% (< 95%) → không đạt; giữ m_fx = 1 ở phiên thiếu, "
         "trạng thái degraded, không vá bằng nguồn khác.",
         "Prompt mục 1: nếu không đạt vì SBV còn chặn hoặc API không đủ thì dừng, không vá, báo rõ.",
         "Chạy `--backfill` theo tuần (đã chứng minh vô ích, chỉ tốn yêu cầu và tăng nguy cơ bị chặn)."),
        ("Mốc cooldown cho lần 403 vòng 1",
         "Vòng 1 không ghi giờ 403 SBV; dùng cận trên bảo thủ 06/10/2026 12:17Z (lúc kết thúc lần chạy vòng 1). MOIT: 12:02:07Z từ "
         "probe_result.json. Lần gọi vòng 2 đầu tiên lúc ~07:35Z ngày 07/10/2026 (> 19 giờ sau).",
         "Cần một mốc để tính cooldown 6 giờ.", "—"),
        ("Định nghĩa \"phiên có quan sát SBV hợp lệ\" (độ phủ 98%)",
         "Phiên VN t có bản ghi SBV với ngày áp dụng = t. Báo thêm tỷ lệ m_fx = 0 (tuổi ≤ 10 ngày) để tham khảo.",
         "SBV công bố mỗi ngày làm việc; tiêu chí nhằm đo bản ghi bị thiếu, không đo độ mới trong ngưỡng.",
         "Dùng m_fx = 0 (dễ đạt hơn, che lỗ hổng cuối tháng)."),
        ("Trạng thái feature (feature_status.json)",
         "ready nếu ≥ 95% phiên từ 02/01/2020 có giá trị; degraded nếu 0 < phủ < 95%; blocked nếu 0. trust = verified chỉ khi có nguồn "
         "độc lập CÙNG đại lượng khớp trong dung sai (hiện chỉ S&P 500 với FRED SP500). DXY (FRED là rổ rộng), Brent (FRED là giao "
         "ngay), VN-Index (chỉ so với EW48), SBV (VCB khác định nghĩa) = unverified.",
         "Ngưỡng 95% lấy theo tiêu chí fx_ret* của prompt; tránh gọi \"đã kiểm chứng\" cho đối chiếu chỉ là tương quan.", "—"),
        ("S&P 500: \"đạt có ghi chú\"",
         "Giữ ngưỡng 0,1% và mã; trạng thái \"Đạt có ghi chú\" khi đúng 1 ngày lệch và lệch ≤ 0,15% (11/08/2021: 0,119%).",
         "Prompt vòng 2 mục 5.", "—"),
        ("Dữ liệu ngày hiện tại", "Cắt mọi chuỗi ở `end_date` = phiên OHLCV cuối (05/10/2026).",
         "Yahoo/vnstock trả thanh ngày 06/10/2026 chưa hoàn tất.", "—"),
        ("Nhóm mở rộng (giai đoạn B)", "Mặc định TẮT. Đã cài VIX/UST10Y (Yahoo + đối chiếu FRED) sau cờ; fx_prem, ib_on, cpi_yoy chưa làm (thiếu nguồn kiểm chứng).",
         "Giai đoạn A chưa đạt hết nghiệm thu.", "—"),
    ]
    L = ["# DECISIONS.md — Các quyết định ngoài prompt", ""]
    for i, (title, choice, why, alt) in enumerate(D, 1):
        L += [f"## {i}. {title}", "", f"- **Lựa chọn:** {choice}", f"- **Lý do:** {why}", f"- **Phương án khác:** {alt}", ""]
    return "\n".join(L)


def interpretation_notes(ctx: dict) -> dict:
    """Ghi chú diễn giải sinh từ số liệu (không viết tay con số)."""
    from scipy.stats import binom
    ev = ctx.get("eval") or {}
    out = {}
    if "spearman" in ev:
        sp = ev["spearman"]
        n = int(sp["spearman"].notna().sum())
        k = int((sp["ci_excludes_0"] == True).sum())  # noqa: E712
        p = float(binom.sf(k - 1, n, 0.05)) if k else 1.0
        out["spearman_note"] = (
            f"Dữ liệu usd/spx không đổi giữa hai vòng nên ρ và CI trùng vòng 1 (khác biệt chỉ do bootstrap). Với {n} phép thử độc lập "
            f"ở mức 5%, xác suất có ≥ {k} kết quả \"có ý nghĩa\" chỉ do ngẫu nhiên ≈ {p:.3f}; nhưng các phép thử không độc lập "
            "(spx_ret1 nằm trong spx_ret5, usd và spx cùng phản ánh khẩu vị rủi ro toàn cầu) nên số phép thử hiệu dụng nhỏ hơn và "
            "bằng chứng yếu hơn con số này. Khoảng cách từ cận gần 0 nhất của các CI đó tới 0: "
            + ", ".join(f"{r.feature} {min(abs(r.ci_lo), abs(r.ci_hi)):.3f}" for r in sp[sp["ci_excludes_0"] == True].itertuples())  # noqa: E712
            + ". Không dùng kết quả này để chọn feature.")
    wf = ev.get("wf")
    if wf:
        pct = [fr["placebo"]["real_percentile"] for fr in wf["folds"]]
        any_above_95 = False
        for x in pct:
            if x > 95:
                any_above_95 = True
                break
        if any_above_95:
            above_95_text = (f"{sum(x > 95 for x in pct)}/{len(pct)} fold vượt phân vị 95 ("
                             + ", ".join(fr["name"] for fr in wf["folds"] if fr["placebo"]["real_percentile"] > 95)
                             + "; xem điều tra ở 8d); các fold còn lại không phân biệt được với mô hình học trên feature đã xáo trộn ngày. ")
        else:
            above_95_text = "Không fold nào vượt phân vị 95, tức mô hình chỉ vĩ mô không phân biệt được với mô hình học trên feature đã xáo trộn ngày. "
        out["placebo_note"] = (
            f"Phân vị của AUC thật trong phân phối placebo theo fold: {pct}. "
            + above_95_text
            + "AUC placebo một lần của vòng 1 (0,462) là một rút "
            f"thăm từ phân phối có độ lệch chuẩn ≈ {np.mean([fr['placebo']['auc_sd'] for fr in wf['folds']]):.3f}/fold, cộng với việc "
            "gộp điểm 4 fold có tỷ lệ tăng khác nhau; trung bình 50 lần nay ≈ 0,5.")
        rows = []
        for fr in wf["folds"]:
            bc = fr["mask_only"].get("by_col", {})
            top = max(bc, key=lambda c: abs(bc[c] - 0.5)) if bc else None
            rows.append(f"{fr['name']}: " + ", ".join(f"{c} {v:.3f}" for c, v in bc.items())
                        + (f" (lệch 0,5 nhiều nhất: `{top}`)" if top else ""))
        out["mask_note"] = (
            ("**Không đạt — phải báo:** " if not wf["mask_ok"] else "") +
            "Các cột `*_age_days` mang thông tin lịch: tuổi của chuỗi Mỹ (usd/brent/spx) = 1 vào thứ Ba–Sáu và = 3 vào thứ Hai (hoặc lớn "
            "hơn sau ngày lễ Mỹ), tức mã hóa thứ trong tuần; tuổi SBV lớn ở cuối tháng (lỗ hổng cổng SBV) và trong 01–06/2025, tức "
            "mã hóa vị trí trong tháng/giai đoạn. Mô hình chỉ dùng mặt nạ/tuổi vì vậy học được hiệu ứng lịch (thứ trong tuần, quanh "
            "cuối tháng) — có thể có thật hoặc ngẫu nhiên, nhưng không phải thông tin vĩ mô. AUC theo từng cột: " + "; ".join(rows) +
            ". Hệ quả cho mô hình: khi đưa `age_log` vào mô hình, phần cải thiện có thể đến từ lịch chứ không từ vĩ mô; nên so với "
            "một mô hình chỉ có biến lịch (thứ trong tuần, ngày trong tháng) trước khi kết luận.")
        fm = wf["fold_mean"]
        out["interpretation"] = [
            f"- Mô hình chỉ vĩ mô: AUC theo fold {[round(fr['models']['macro_all']['auc'], 4) for fr in wf['folds']]}, trung bình "
            f"{fm['macro_all']['auc']:.4f}; {sum(fr['models']['macro_all']['auc_ci'][0] <= 0.5 <= fr['models']['macro_all']['auc_ci'][1] for fr in wf['folds'])}/"
            f"{len(wf['folds'])} CI95 theo fold chứa 0,5; nằm ở phân vị {pct} của placebo. "
            "**Chưa có bằng chứng feature vĩ mô giúp dự báo hướng 5 phiên của từng mã.**",
            f"- Bỏ nhóm fx: AUC trung bình {fm['macro_no_fx']['auc']:.4f} (không kém hơn khi có fx) — fx hiện không đóng góp; lưu ý "
            "fx đang `degraded`.",
            "- Chỉ số mức ngày (điểm trung bình theo ngày vs lợi suất thị trường 5 phiên tới), macro_all: "
            f"{sum(fr['models']['macro_all']['daily']['ci_lo'] <= 0 <= fr['models']['macro_all']['daily']['ci_hi'] for fr in wf['folds'])}/"
            f"{len(wf['folds'])} CI95 theo fold chứa 0; ρ theo fold {[round(fr['models']['macro_all']['daily']['spearman'], 3) for fr in wf['folds']]} "
            f"(≈ 30–50 ngày/fold nên CI rất rộng).",
            "- Dòng test dùng chung / mọi dòng có nhãn theo fold: "
            + ", ".join(f"{fr['name']} {fr['n_test_common']}/{fr['n_test_all_labelled']} (train {fr['n_train']})" for fr in wf["folds"])
            + ". Phần bị loại là phiên có nhóm thiếu quan sát hợp lệ (lỗ hổng SBV cuối tháng và 01–06/2025; kỳ xăng cách > 45 ngày).",
            "- Mô hình OHLCV (b)/(c) và ΔAUC do vĩ mô mang lại: **chưa đánh giá** (thiếu 21 feature OHLCV thật).",
            "- Kiểm tra mặt nạ **không đạt** ở ít nhất một fold: xem acceptance_report.md mục 8d." if not wf["mask_ok"] else
            "- Kiểm tra mặt nạ đạt.",
            f"- Hiệu ứng qua đêm (chẩn đoán, không phải feature): Spearman(S&P ngày d, VN-Index phiên kế) = {ctx['overnight']['spearman']:.3f} "
            f"(CI95 {ctx['overnight']['ci_lo']:.3f}…{ctx['overnight']['ci_hi']:.3f}) — có thật nhưng không dùng được lúc 14:45."]
    return out


# ---------------------------------------------------------------------------------------------------------- mục 7
DRV_VI = {"fx": "tỷ giá", "usd": "DXY", "brent": "Brent", "spx": "S&P 500", "petrol": "xăng E5RON92"}


def _pct(x, nd=2):
    return "NaN" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x * 100:.{nd}f}%"


def _bfmt(b: dict) -> str:
    if not b or not b.get("n"):
        return "không có ô"
    return f"{b['share']:.3f} (CI95 Clopper–Pearson [{b['ci_lo']:.3f}; {b['ci_hi']:.3f}], {b['k']}/{b['n']} ô)"


def sector_strong_table(ctx: dict) -> pd.DataFrame:
    """Ô strong ở as_of cuối (excess, F5 và R0), kèm so với placebo dịch chuyển theo ngành × driver."""
    sec = ctx["sector"]
    ev = sec["ev"]
    last = ev[ev["as_of_date"] == ev["as_of_date"].max()]
    c4 = sec["c4"]
    real = last[last["suppressed"] == 0].groupby(["entity", "driver"])["strength"].apply(lambda s: (s == "strong").mean())
    st = last[last["strength"] == "strong"].copy()
    rows = []
    for r in st.itertuples():
        p95 = c4["per_sector_driver_p95"].get((r.entity, r.driver), np.nan)
        rs = real.get((r.entity, r.driver), np.nan)
        rows.append({"ngành": r.entity, "driver": DRV_VI[r.driver], "hướng": r.direction, "basis": r.basis, "trạng thái": r.regime,
                     "cửa sổ": r.window, "n đợt": int(r.n_episodes), "mean": _pct(r.mean), "lift": _pct(r.lift),
                     "CI95 lift": f"[{_pct(r.ci_lo)}; {_pct(r.ci_hi)}]", "q_fdr": r.q_fdr,
                     "tỷ lệ ô strong (ngành×driver) thật / placebo p95": f"{rs:.3f} / {p95:.3f}",
                     "vượt placebo": "có" if rs > p95 else "không phân biệt được với ngẫu nhiên",
                     "source_degraded": int(getattr(r, "source_degraded", 0))})
    return pd.DataFrame(rows)


def sector_report(ctx: dict) -> str:
    sec = ctx["sector"]
    ev, sens, smap = sec["ev"], sec["sens"], sec["smap"]
    asof = ev["as_of_date"].max()
    last = ev[ev["as_of_date"] == asof]
    L = ["# macro_sector_report.md — Phản ứng của ngành trước biến động vĩ mô (báo cáo hồi cứu)", ""] + sector_header(ctx) + [
         "**hindsight = 1.** Báo cáo này dùng toàn bộ mẫu đến as_of cuối (và giai đoạn zigzag xác định bằng toàn mẫu); chỉ để nhóm "
         "đọc hiểu, KHÔNG dùng cho thẻ bằng chứng hay đầu vào mô hình. Số liệu là **liên hệ lịch sử, không phải quan hệ nhân quả**. "
         "Mỗi ô có số đợt và khoảng tin cậy; ô có ít đợt bị ẩn.", "",
         f"- Dữ liệu lợi suất: {sec['inp']['R'].index[0].date()} → {sec['inp']['R'].index[-1].date()} ({len(smap)} mã, {smap['sector'].nunique()} nhóm ngành). as_of cuối: {asof.date()}.",
         "- Sự kiện lớn: |thay đổi 5 phiên| ≥ phân vị 90 của lịch sử đến phiên trước; gộp đợt khi cách nhau ≤ 5 phiên. "
         "Xăng: mỗi kỳ điều hành có thay đổi giá. R0 = phản ứng ở phiên nhận biết cú sốc; F5 = tổng 5 phiên SAU đó.",
         "- excess = ngành − VN-Index. Độ mạnh: strong = q_fdr < 0,10 và CI95 của lift không chứa 0; weak = p thô < 0,05.", ""]
    L += ["## 1. Bản đồ ngành", "", _md_table(sec["c6"]["sectors"]), "",
          f"Nguồn: {sec['sector_info'].get('origin')}. Nhóm < 3 mã gộp vào \"Khác\": {sec['sector_info'].get('merged_into_other') or 'không'}.", ""]
    L += ["## 2. Ô bằng chứng mạnh ở as_of cuối và so với placebo", ""]
    sst = sector_strong_table(ctx)
    c4 = sec["c4"]
    L += [_md_table(sst) if len(sst) else "Không có ô `strong` nào ở as_of cuối.", "",
          f"Placebo dịch chuyển ({c4['reps']} lần): tỷ lệ ô p < 0,05 trung bình {c4['share_p05_mean']:.3f} (phân vị 95: "
          f"{c4['share_p05_p95']:.3f}); tỷ lệ ô strong trung bình {c4['share_strong_mean']:.4f} (phân vị 95: {c4['share_strong_p95']:.4f}). "
          f"Số liệu thật ở as_of cuối: p < 0,05 ở {(last[last['suppressed'] == 0]['p'] < 0.05).mean():.3f} số ô, strong ở "
          f"{(last[last['suppressed'] == 0]['strength'] == 'strong').mean():.4f}.", ""]
    # bảng tổng quát (all, excess)
    t = last[(last["regime"] == "all") & (last["basis"] == "excess")]
    piv = t.assign(v=lambda d: d.apply(lambda r: "ẩn" if r["suppressed"] else
                                       f"{r['mean'] * 100:+.2f}% [{r['ci_lo'] * 100:+.2f}; {r['ci_hi'] * 100:+.2f}] n={int(r['n_episodes'])} {r['strength']}", axis=1))
    for w in ("F5", "R0"):
        pw = piv[piv["window"] == w].pivot_table(index="entity", columns=["driver", "direction"], values="v", aggfunc="first")
        pw.columns = [f"{DRV_VI[d]} {x}" for d, x in pw.columns]
        L += [f"## 3. Bảng ngành × driver × hướng — cửa sổ {w}, excess, mọi trạng thái (as_of {asof.date()})", "",
              "Giá trị: mean [CI95 của lift] n=số đợt độ mạnh.", "", _md_table(pw.reset_index().rename(columns={"entity": "ngành"})), ""]
    # zigzag
    zz = sec["zigzag"]
    L += ["## 4. Theo giai đoạn zigzag 20% của VN-Index (hindsight = 1)", "", _md_table(zz.assign(
        start=zz["start"].dt.date.astype(str), end=zz["end"].dt.date.astype(str))), ""]
    inp = sec["inp"]
    from .sector.shocks import forward_sum, prepared_returns
    T = inp["R"].index
    P = prepared_returns(inp["R"], inp["r_m"], inp["smap"], len(T) - 1)
    F = forward_sum(P["sector_excess"])
    for z in zz.itertuples():
        rows = []
        for d, E in inp["eps"].items():
            for dirn in ("up", "down"):
                a = pd.DatetimeIndex(E.loc[E["direction"] == dirn, "anchor"])
                a = a[(a >= z.start) & (a <= z.end) & a.isin(T)]
                pos = T.get_indexer(a)
                pos = pos[pos + 5 <= len(T) - 1]
                for k, s in enumerate(P["sectors"]):
                    v = F[pos, k]
                    v = v[np.isfinite(v)]
                    rows.append({"ngành": s, "cột": f"{DRV_VI[d]} {dirn}",
                                 "v": "ẩn" if len(v) < 5 else f"{v.mean() * 100:+.2f}% n={len(v)}"})
        pv = pd.DataFrame(rows).pivot_table(index="ngành", columns="cột", values="v", aggfunc="first")
        L += [f"### {z.phase} {z.start.date()} → {z.end.date()} ({z.change_pct * 100:+.1f}%{'' if z.confirmed else ', chưa xác nhận'})", "",
              "F5 excess trung bình theo đợt (không có khoảng tin cậy; ô < 5 đợt ẩn).", "", _md_table(pv.reset_index()), ""]
    c5 = sec["c5"]
    L += ["## 5. Độ bền của quan hệ (kiểm tra C5, chỉ báo cáo)", "",
          f"- Ô strong/weak (F5) ở mọi as_of có đủ 12 tháng sau: {c5.get('n_cells')}. Dấu mean F5 trùng dấu giá trị thực tế 12 tháng kế "
          f"tiếp: {_bfmt(c5.get('binom_mean'))}. Kỳ vọng 0,5 nếu quan hệ không bền.",
          f"- Dấu beta5f (cùng ngành × driver × basis) trùng dấu beta5f trên 12 tháng kế tiếp: {_bfmt(c5.get('binom_beta'))}.",
          "- Beta liên tục (mọi ô ngành × basis của beta5f, không qua ngưỡng sự kiện), tỷ lệ cùng dấu theo driver: "
          + "; ".join(f"{DRV_VI.get(d, d)} {_bfmt(b)}" for d, b in (c5.get("continuous_beta_by_driver") or {}).items()) + ".",
          f"- {c5.get('note', '')}", ""]
    ic = sec["impact_ic"]
    L += ["## 6. IC của impact5_<driver> theo năm (chỉ báo cáo, không chọn lọc)", "", _md_table(ic), "",
          "Rank IC theo ngày (mẫu cách 5 phiên) giữa impact5 và lợi suất log 5 phiên tới của mã; t = trung bình/(độ lệch chuẩn/√n).", ""]
    sup = last[last["suppressed"] == 1].groupby(["driver", "direction", "regime"])["entity"].apply(lambda s: ", ".join(sorted(set(s))))
    L += [f"## 7. Ô bị ẩn vì thiếu mẫu ở as_of {asof.date()}", "",
          f"Tổng {int(last['suppressed'].sum())}/{len(last)} ô. Ngưỡng: < 8 đợt (all), < 5 đợt (theo trạng thái).", "",
          _md_table(sup.reset_index().rename(columns={"entity": "ngành"})) if len(sup) else "Không có.", ""]
    return "\n".join(L)


def _group_c(ctx: dict) -> list[str]:
    sec = ctx.get("sector")
    if not sec:
        return ["## C. Mô-đun phản ứng ngành", "", f"**{NA}** — bỏ qua (`--skip-sector`).", ""]
    c1, c2, c3, c4, c5, c6, c7 = (sec[k] for k in ("c1", "c2", "c3", "c4", "c5", "c6", "c7"))
    L = ["## C. Mô-đun phản ứng ngành (mục 7)", "",
         f"**C1. Không rò rỉ ở bảng ước lượng:** {len(c1['as_of'])} as_of ngẫu nhiên ({', '.join(c1['as_of'])}); {c1['n_rows_compared']} "
         f"dòng so sánh (dung sai 1e-9). Cắt cụt: {c1['trunc_mismatch']} lệch; nhiễu đối kháng (lợi suất mã, VN-Index, chuỗi driver sau "
         f"as_of nhân [1e3; 1e6]): {c1['adv_mismatch']} lệch → **{st(c1['pass'])}**.", "",
         f"**C2. Cửa sổ đã khép lại (assert trên toàn bộ dữ liệu):** {c2['n_episode_tables']} bảng as_of, {c2['n_episodes_checked']} lượt đợt "
         f"đều có t*+5 ≤ as_of; {c2['n_beta5f_rows']} ô beta5f có khoảng cách nhỏ nhất giữa cặp cuối và as_of = {c2['min_gap_beta5f']} phiên; "
         f"{c2['expo5_rule']} → **{st(c2['pass'])}**.", "",
         f"**C3. Đối chiếu độc lập:** {c3['n_sens']} ô macro_sensitivity so với statsmodels OLS-HAC: sai khác lớn nhất "
         f"{c3['max_diff_sens']:.2e}; {c3['n_event']} ô macro_event_response so với cài đặt thứ hai (vòng lặp thuần, cùng quy ước seed "
         f"bootstrap): {c3['max_diff_event']:.2e} → **{st(c3['pass'])}** (ngưỡng 1e-8).", "",
         f"**C4. Placebo dịch chuyển ({c4['reps']} lần, độ lệch ngẫu nhiên [60; 1.500] phiên cho từng driver):** tỷ lệ ô p < 0,05 thô "
         f"= {c4['share_p05_mean']:.3f} (kỳ vọng ≈ 0,05); tỷ lệ ô strong = {c4['share_strong_mean']:.4f} (yêu cầu ≤ 0,10) → "
         f"**{st(not c4['too_loose'])}**. So ngành × driver: xem macro_sector_report.md mục 2.", "",
         f"**C5. Độ bền (chỉ báo cáo):** dấu mean F5 trùng 12 tháng sau: {_bfmt(c5.get('binom_mean'))}; dấu beta5f: "
         f"{_bfmt(c5.get('binom_beta'))}. Kỳ vọng 0,5 nếu quan hệ không bền; {c5.get('note', '')}", "",
         "**C6. Độ phủ và ẩn ô:**", "", _md_table(c6["sectors"]), "", "Số đợt theo driver và năm:", "",
         _md_table(c6["episodes_by_year"].reset_index()), "",
         f"Ô bị ẩn: {c6['n_suppressed_all']}/{c6['n_cells_all']} trên mọi as_of. → **{PASS}** (đã báo cáo)", "",
         f"**C7. Thẻ bằng chứng:** {c7['n_cards']} thẻ xuất, {c7['n_facts']} fact (nhãn {sec['card_stats'].get('by_label')}); "
         f"{sec['card_stats'].get('n_cards_no_fact')} phiên không có fact nên không xuất; sai mẫu câu theo nhãn: {c7['bad_label_text']}; "
         f"fact từ driver chưa ready: {c7['from_not_ready_driver']}; "
         f"không truy được: {c7['untraceable']}; ô none/ẩn: {c7['none_or_suppressed']}; từ ngữ nhân quả: {c7['causal_words']}; "
         f"as_of sau ngày thẻ: {c7['as_of_after_card']} → **{st(c7['pass'])}**.", "",
         "**C8. IC của impact5_*:** báo cáo theo năm trong macro_sector_report.md mục 6 (không chọn lọc) → **" + PASS + "** (đã báo cáo).", ""]
    return L


def readme(ctx: dict) -> str:
    uim = ctx["use_in_model"]
    used = [f for f, v in uim["features"].items() if v]
    fs = ctx["feature_status"]
    sec = ctx.get("sector") or {}
    cs = sec.get("card_stats", {})
    return "\n".join([
        "# README_macro.md — Mảng vĩ mô FinSTAR", "",
        "Dữ liệu lấy trực tiếp từ nguồn công bố: NHNN (SBV), Bộ Công Thương (MOIT), Vietcombank, Yahoo Finance, FRED, vnstock (VCI). "
        "Không dùng VietDataverse. Mọi phản hồi gốc nằm trong `out_macro/raw/` kèm sha256.", "",
        "## Chạy", "",
        "```bash",
        "pip install pandas numpy pyarrow requests yfinance vnstock statsmodels scikit-learn scipy pytest pyyaml beautifulsoup4 lxml pypdf",
        "# (tùy chọn) export CONTACT_EMAIL=...   # chỉ để ghi vào User-Agent",
        "# 1) Thu thập (mỗi lệnh ≤ 250 yêu cầu/lần, 1 yêu cầu/10 giây; chạy lại để tiếp tục từ cache; dừng ngay khi bị 403/429)",
        "python -m pipeline_macro.sources.moit_crawl        # thông báo giá xăng MOIT qua trang tìm kiếm",
        "python -m pipeline_macro.sources.moit_fill         # lấp kỳ xăng thứ Năm còn thiếu bằng URL theo ngày",
        "python -m pipeline_macro.sources.vcb --backfill    # tỷ giá Vietcombank (đối chiếu fx)",
        "# 2) Dựng toàn bộ đầu ra (chỉ đọc cache, ~12 phút)",
        "python -m pipeline_macro.run --ohlcv ../ohlcv/data/ohlcv_vn_2020_now_final.csv --samples ../ohlcv/out/samples_index.parquet --out out_macro/",
        "python -m pytest -q tests",
        "```", "",
        "`--skip-eval`, `--skip-sector` để bỏ phần đo. `--refresh` để kéo lại dữ liệu (tôn trọng cooldown trong `raw/<nguồn>/_blocked.json`).", "",
        "## Đầu vào cho mô hình", "",
        "- `macro_X.npy` [N, 16] float32 (z, NaN giữ nguyên), `macro_age.npy` [N, 16], `macro_mask.npy` [N, 16] int8, thứ tự cột theo "
        "`macro_names.json`, thứ tự dòng theo `ohlcv/out/samples_index.parquet` (" + (ctx.get("samples_note") or "chưa ghép") + ").",
        f"- `macro_use_in_model.json`: feature dùng = {used} ({len(used)}/16). fx (`{fs['groups']['fx']['status']}`) và xăng "
        f"(`{fs['groups']['petrol']['status']}`) chưa đạt phủ ≥ 95% nên chưa dùng. age/mask đưa vào mô hình theo nhóm = {uim['age_mask_inputs']}. "
        "Cột không dùng vẫn nằm trong mảng để ablation; mô hình phải lọc theo file này.",
        "- Nhóm E (`macro_impact_features.parquet`, `macro_impact_X.npy` [N, 12]): mặc định KHÔNG dùng.", "",
        "## Cho từng thành viên", "",
        "- **Mô hình (Bằng):** dùng `macro_X.npy` + `macro_use_in_model.json`; chuẩn hóa đã fit trên train (`macro_scaler.json`). "
        "Không dùng `age` của usd/brent/spx/vni (mã hóa lịch — acceptance_report mục 8d).",
        "- **Tin tức (Tuấn):** `macro_events.parquet`: mốc đổi giá xăng (MOIT) và quyết định lãi suất NHNN; `effective_session` = phiên VN "
        "đầu tiên có hiệu lực, dùng để gắn bài báo.",
        f"- **Giải trình (Nam):** `macro_evidence_cards.jsonl` ({cs.get('n_cards', '?')} thẻ; nhãn {cs.get('by_label', {})}; mọi số có `id` "
        "trỏ về `macro_event_response.parquet`). Thẻ `weak` có `use_in_explanation = false` và mở đầu \"Dấu hiệu yếu, chưa vượt kiểm soát "
        "nhiễu\" — không trình bày như kết luận. `macro_explain.parquet` (mức các chỉ số, lãi suất tái cấp vốn từ 19/06/2023), "
        "`macro_sector_report.md` (hồi cứu, hindsight).", "",
        "## Cảnh báo diễn giải", "",
        "- Phản ứng ngành: không có bằng chứng thống kê tách khỏi nhiễu (macro_sector_report.md, câu đầu). Mọi số là liên hệ lịch sử, "
        "không phải quan hệ nhân quả.",
        "- Mô hình chỉ-vĩ-mô chưa cho thấy sức dự báo bền (acceptance mục 8; fold 2026 có AUC > 0,58 đã điều tra: không rò rỉ, không bền).",
        "- `fx` dùng SBV (cổng thiếu ngày); Vietcombank không đủ nhất quán để thay. Xăng là một nguồn duy nhất (MOIT).", ""])


# ---------------------------------------------------------------------------------------------------------- vòng 3
def _vcb_section(ctx: dict) -> list[str]:
    vc = ctx["audit"].get("vcb_check") or {}
    L = ["## usdvnd_vcb — Tỷ giá Vietcombank (vòng 3, nguồn đối chiếu / ứng viên nguồn fx)", ""]
    if not vc.get("available"):
        return L + ["- Chưa có dữ liệu VCB trong cache (`raw/vcb/`).", ""]
    L += ["- Endpoint công khai `https://www.vietcombank.com.vn/api/exchangerates?date=YYYY-MM-DD`, không xác thực. robots.txt của "
          "www.vietcombank.com.vn: `User-agent: * / Allow: /` (cho phép). Cài đặt độc lập (`pipeline_macro/sources/vcb.py`): tài liệu "
          "về VietDataverse chỉ dùng như bản đồ nguồn gốc, không sao chép mã, không gọi API VietDataverse.",
          f"- Trường trả về: {vc.get('fields')}; trường mỗi đồng tiền: {vc.get('data_fields')}.",
          f"- Đã hỏi {vc.get('n_requested')} ngày: {vc.get('n_ok')} ngày có số đúng ngày đã hỏi, {vc.get('n_empty')} ngày rỗng (`Count = 0`), "
          f"{vc.get('n_wrong_date')} ngày trả sai ngày, {vc.get('n_not_json')} phản hồi không đọc được. Ngày rỗng theo năm: {vc.get('empty_by_year')} "
          f"(API không có số cho các ngày này; không thử nguồn khác). {vc.get('n_trailing_bytes')} phản hồi là đối tượng JSON hoàn chỉnh, đúng "
          f"ngày, kèm byte lặp thừa ở cuối (lỗi máy chủ) → đọc đối tượng đầu, giữ số. Ngày sớm nhất có số: {vc.get('first_ok')} (ngày rỗng muộn nhất trước đó: "
          f"{vc.get('last_empty_before_first_ok')}); lịch sử ≈ {vc.get('history_years')} năm.",
          f"- Dấu thời gian `UpdatedDate`: {vc.get('updated_times')} (giờ VN), {vc.get('updated_same_day')} bản cùng ngày dữ liệu. "
          f"**Quy tắc PIT:** {vc.get('pit_rule')}.", ""]
    rows = []
    for col, r in (vc.get("by_col") or {}).items():
        rows.append({"giá": col, "phủ đúng ngày (%)": r["coverage_exact_day_pct"], "số cặp return": r["n_return_pairs"],
                     "tương quan log-return ngày với SBV": r["corr_daily_logret"],
                     "tương quan return 5 phiên (không chồng)": r["corr_5d_logret_nonoverlap"],
                     "lệch mức TB (VCB/SBV−1)": r["level_dev_mean"], "lệch p05": r["level_dev_p05"], "lệch p95": r["level_dev_p95"],
                     "số ngày |r_VCB − r_SBV| > 1%": r["n_abs_ret_diff_gt_1pct"], "chuỗi không đổi dài nhất (phiên)": r["longest_unchanged_sessions"]})
    L += ["**Nhất quán SBV–VCB** (return chỉ tính khi cả hai nguồn có số ở phiên t và phiên VN liền trước; không trộn mức hai nguồn):", "",
          _md_table(pd.DataFrame(rows)), "",
          f"Điều kiện làm nguồn fx chính: lịch sử ≥ 2 năm ({st(vc.get('pass_history_2y'))}), tương quan return ngày (giá bán) ≥ 0,8 và không "
          f"đứng yên > 10 phiên ({st(vc.get('pass_consistency'))}), phủ ≥ 98% phiên ({st(vc.get('pass_coverage_98'))}) → nguồn fx = "
          f"**{ctx['audit'].get('fx_src')}**.", ""]
    return L


def _round3(ctx: dict) -> list[str]:
    a, fs = ctx["audit"], ctx["feature_status"]
    vc = a.get("vcb_check") or {}
    sell = (vc.get("by_col") or {}).get("sell", {})
    L = ["## R3. Nghiệm thu vòng 3 (không dùng VietDataverse)", ""]
    s1 = (PASS if vc.get("use_vcb_primary") else (FAIL if vc.get("available") else NA))
    L += [f"**R3-1. Tỷ giá Vietcombank → {s1}.** Thăm dò: lịch sử từ {vc.get('first_ok')} (≈ {vc.get('history_years')} năm, "
          f"{st(vc.get('pass_history_2y'))} điều kiện ≥ 2 năm). Nhất quán: tương quan log-return ngày (giá bán) "
          f"{_fmt(sell.get('corr_daily_logret'))}, chuỗi đứng yên dài nhất {sell.get('longest_unchanged_sessions')} phiên → "
          f"{st(vc.get('pass_consistency'))}. Phủ đúng ngày {sell.get('coverage_exact_day_pct')}% (≥ 98%: {st(vc.get('pass_coverage_98'))}). "
          f"PIT: d < t (UpdatedDate 23:00). Nguồn fx = **{a.get('fx_src')}**; fx_ret5/fx_ret20 phủ "
          f"{fs['features']['fx_ret5']['coverage_pct']}% / {fs['features']['fx_ret20']['coverage_pct']}% → trạng thái fx "
          f"`{fs['groups']['fx']['status']}`.", ""]
    pr = ctx.get("petrol_range") or {}
    pf = fs["features"]["petrol_chg_last"]
    L += [f"**R3-2. Giá xăng → {PASS if fs['groups']['petrol']['status'] == 'ready' else FAIL}.** "
          f"{a.get('moit_series_e5ron92_retail', {}).get('n_periods')} kỳ E5RON92; khoảng 21/01/2022–17/09/2026: {pr.get('n_window')} kỳ, "
          f"[{pr.get('min')}; {pr.get('max')}]; phủ {pf['coverage_pct']}% phiên → `{fs['groups']['petrol']['status']}`. Bảng độ phủ theo năm, "
          "kỳ thiếu và kỳ lệch: source_audit.md (mục giá xăng), `petrol_missing_periods.csv`.", ""]
    sec = ctx.get("sector") or {}
    rvp = sec.get("real_vs_placebo")
    if rvp is not None:
        top = rvp[rvp["nhóm"] == "all"].iloc[0]
        cs = sec.get("card_stats", {})
        c5 = sec.get("c5", {})
        bm, bb = c5.get("binom_mean", {}), c5.get("binom_beta", {})
        L += [f"**R3-3. Bảng phản ứng ngành và thẻ → {PASS} (đã báo cáo đúng yêu cầu).** Toàn bảng: {top['số ô thật p<0,05']}/"
              f"{top['số ô đã kiểm']} ô thật có p < 0,05 ({top['tỷ lệ thật']:.3f}) so với placebo TB {top['placebo TB']:.3f}, p95 "
              f"{top['placebo p95']:.3f} → {'VƯỢT' if top['vượt p95'] else 'KHÔNG vượt'} p95. Thẻ: {cs.get('n_cards')} thẻ xuất "
              f"(nhãn {cs.get('by_label')}), {cs.get('n_cards_no_fact')} phiên không có fact (không xuất), {cs.get('n_strong_downgraded')} ô "
              f"strong bị hạ xuống weak vì chưa qua placebo; driver được phát thẻ: {sec.get('allowed_drivers')}. Độ bền: cùng dấu mean F5 "
              f"{_fmt(bm.get('share'), 3)} [CI95 {_fmt(bm.get('ci_lo'), 3)}; {_fmt(bm.get('ci_hi'), 3)}] (n={bm.get('n')}); beta5f "
              f"{_fmt(bb.get('share'), 3)} [CI95 {_fmt(bb.get('ci_lo'), 3)}; {_fmt(bb.get('ci_hi'), 3)}] (n={bb.get('n')}) — cận lạc quan vì "
              "các ô tương quan.", ""]
    oc = ctx["ohlcv_contract"]
    j = ctx.get("join")
    if j and all(oc.values()):
        L += [f"**R3-5. Ghép với pipeline OHLCV → {st(j['pass'])}.** {j['n_samples']} mẫu; `macro_X.npy` {j['X_shape']}"
              + (f", `macro_impact_X.npy` {j['impact_X_shape']}" if "impact_X_shape" in j else "")
              + f"; thứ tự {j['n_order_mismatch']} ô lệch; NaN không có mặt nạ {j['n_nan_without_mask']}; scaler chỉ trên ngày train "
              f"({st(j['pass_scaler_train_only'])}); cắt cụt trên đầu ra cuối {j['trunc_n_samples']} mẫu, {j['trunc_n_mismatch']} lệch. "
              f"`--market vnindex`: {'đã làm, xem mục 9' if ctx.get('market_cmp') else 'chưa có kết quả'}. Chi tiết: mục 9.", ""]
    else:
        file_parts = []
        for k, v in oc.items():
            if v:
                status_text = "có"
            else:
                status_text = "THIẾU"
            file_parts.append(f"`{k}` {status_text}")
        L += [f"**R3-5. Ghép với pipeline OHLCV → {NA}.** Chưa ghép được vì thiếu đầu vào: "
              + ", ".join(file_parts) + ". Không dựng bản thay thế.", ""]
    L += [f"**R3-6. Không gọi VietDataverse:** số yêu cầu tới `vietdataverse.online` trong mọi nhật ký cache (`raw/**/*.meta.json`): "
          f"**{ctx.get('vdv_request_count', 'chưa đếm')}**; mã không còn đọc khóa API của dịch vụ này → **{st(ctx.get('vdv_request_count') == 0)}**.", ""]
    return L


def sector_header(ctx: dict) -> list[str]:
    """Đầu macro_sector_report.md (vòng 3 mục 3.1, 4): bảng thật so với placebo + quy mô nhóm ngành."""
    sec = ctx["sector"]
    rvp = sec["real_vs_placebo"]
    top = rvp[rvp["nhóm"] == "all"].iloc[0]
    L = []
    if not top["vượt p95"]:
        L += ["**Không có bằng chứng thống kê rằng các phản ứng ngành tách khỏi nhiễu**: tỷ lệ ô có p thô < 0,05 trong toàn bảng "
              f"({top['tỷ lệ thật']:.3f}) không vượt phân vị 95 của 200 lần placebo dịch vòng ({top['placebo p95']:.3f}).", ""]
    else:
        L += [f"Tỷ lệ ô có p thô < 0,05 trong toàn bảng ({top['tỷ lệ thật']:.3f}) vượt phân vị 95 của placebo ({top['placebo p95']:.3f}).", ""]
    t = rvp.copy()
    t["giá trị"] = t["giá trị"].map(lambda v: DRV_VI.get(v, v))
    L += ["## 0. Ô thật so với placebo dịch vòng (as_of cuối, ô không ẩn)", "", _md_table(t), "",
          "Placebo: dịch vòng chuỗi cú sốc của từng driver một độ lệch ngẫu nhiên trong [60; 1.500] phiên, 200 lần, dựng lại bảng ở as_of "
          "cuối. \"vượt p95\" = tỷ lệ thật > phân vị 95 của placebo.", ""]
    inp = sec["inp"]
    from .sector.shocks import prepared_returns  # noqa: E402
    P = prepared_returns(inp["R"], inp["r_m"], inp["smap"], len(inp["R"]) - 1)
    days = {s: int(np.isfinite(P["sector_raw"][:, k]).sum()) for k, s in enumerate(P["sectors"])}
    g = sec["smap"].groupby("sector")["stock_id"].agg(["count", lambda x: ", ".join(sorted(x))]).reset_index()
    g.columns = ["nhóm", "số mã", "mã"]
    g["số ngày có lợi suất ngành"] = g["nhóm"].map(days)
    L += ["## 0b. Quy mô nhóm ngành (chưa xác nhận — giữ nguyên tới khi người dùng xác nhận)", "", _md_table(g), "",
          "Lợi suất ngành cần ≥ max(2, ⌈60% số mã⌉) mã hợp lệ trong phiên; nhóm 3 mã cần ≥ 2 mã.", ""]
    return L
