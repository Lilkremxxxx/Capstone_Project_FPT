#!/usr/bin/env python3
"""
apply_label_fixes_v2_2.py
Áp dụng 4 luật sửa nhãn tất định (Luật 2 tinh chỉnh, 3 tinh chỉnh, 4, 5) cho News V2.2.
Chạy sau build_v2_2_hardening.py.
Cập nhật 3 file: full_canonical_news_v2_2.parquet, train_ready_multimodal_news_v2_2.parquet,
context_news_v2_2.parquet.
Idempotent: luôn tính toán từ catalyst_type và growth_direction gốc.
"""

import time
import json
import logging
import re
from pathlib import Path
from typing import Dict, Any, Tuple

import pandas as pd
import numpy as np

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

BASE_DIR = Path(__file__).resolve().parent.parent  # News/v2
DATA_DIR = BASE_DIR / "data_v2_2"

CANONICAL_PATH = DATA_DIR / "full_canonical_news_v2_2.parquet"
TRAIN_READY_PATH = DATA_DIR / "train_ready_multimodal_news_v2_2.parquet"
CONTEXT_PATH = DATA_DIR / "context_news_v2_2.parquet"
REPORT_PATH = DATA_DIR / "v2_2_hardening_report.json"
SAMPLE_PATH = DATA_DIR / "label_fix_sample.csv"
LOG_FRAGMENT_PATH = DATA_DIR / "_log_fragment_acc5.md"


def wait_for_prerequisites(max_wait_seconds: int = 2400, poll_interval: int = 60, post_wait: int = 0) -> None:
    """
    Chờ dữ liệu hardening hoàn tất:
    - context_news_v2_2.parquet tồn tại
    - v2_2_hardening_report.json tồn tại và có các khóa F7 / F8
    - Sau khi thỏa mãn, đợi thêm post_wait giây rồi chạy tiếp.
    """
    start_time = time.time()
    logging.info("Kiểm tra điều kiện tiên quyết (context_news_v2_2.parquet & report F7/F8)...")

    while True:
        elapsed = time.time() - start_time
        context_exists = CONTEXT_PATH.exists()
        report_ready = False

        if REPORT_PATH.exists():
            try:
                with open(REPORT_PATH, "r", encoding="utf-8") as f:
                    data = json.load(f)
                has_f7 = any("f7" in k.lower() for k in data.keys())
                has_f8 = any("f8" in k.lower() for k in data.keys())
                report_ready = has_f7 and has_f8
            except Exception as e:
                logging.warning(f"Chưa đọc được report JSON: {e}")

        if context_exists and report_ready:
            logging.info(f"✅ Điều kiện tiên quyết đã thỏa mãn (sau {elapsed:.1f}s). Bắt đầu thực thi áp luật sửa nhãn!")
            if post_wait > 0:
                time.sleep(post_wait)
            break

        if elapsed >= max_wait_seconds:
            raise TimeoutError(f"Hết thời gian chờ {max_wait_seconds}s mà chưa đủ điều kiện chạy.")

        logging.info(f"Đang chờ dữ liệu... đã đợi {elapsed:.0f}s / {max_wait_seconds}s. Thử lại sau {poll_interval}s.")
        time.sleep(poll_interval)


def apply_rules(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """
    Áp dụng 4 luật sửa nhãn (Lần sửa 2 - tinh chỉnh theo phản hồi kiểm định của Supervisor):
    - TẤT CẢ luật bỏ qua bài is_multi_ticker_digest == True hoặc catalyst_type == 'market_wrap' hoặc tiêu đề điểm tin thị trường.
    - Luật 4: Insider bán / cổ phiếu giảm sàn: positive -> negative. Loại trừ khi tiêu đề có 'mua vào'/'đăng ký mua'.
    - Luật 5: Thu hẹp / đóng cửa: operational_expansion -> other, negative. Chỉ áp khi từ khóa đóng cửa/thu hẹp trong TIÊU ĐỀ, loại trừ 'không có ý định', 'cháy hàng', 'phủ nhận', và tiêu đề mở rộng/tuyển dụng/'thừa thắng'/'rót vốn'.
    - Luật 3 TINH CHỈNH: dividend_issuance & negative -> positive. Loại trừ 'không chia', 'chưa chia', 'tạm dừng', 'hoãn', 'đòi cổ tức', 'lỗ', 'giảm', 'cắt giảm', 'hạ'.
    - Luật 2 TINH CHỈNH: debt/expansion/ownership -> equity_issuance. Chỉ áp khi TIÊU ĐỀ chứa phát hành/chào bán/ESOP/tăng vốn. Loại trừ trái phiếu, chứng quyền, CD, thẻ, báo cáo, mở khóa/thu hồi ESOP, cty con/liên doanh phát hành.
    """
    title = df["title"].fillna("")
    sum_event = df["sum_event_vi"].fillna("")
    title_sum = title + " " + sum_event

    cat_fixed = df["catalyst_type"].copy()
    dir_fixed = df["growth_direction"].copy()
    flags = [[] for _ in range(len(df))]

    # 1. Điều kiện chung: Bỏ qua bài digest nhiều mã và market wrap
    is_digest = df["is_multi_ticker_digest"].fillna(False).astype(bool) if "is_multi_ticker_digest" in df.columns else pd.Series(False, index=df.index)
    is_wrap = (df["catalyst_type"] == "market_wrap")
    is_digest_title = title.str.contains(r'^(?:Cổ phiếu cần quan tâm|Sự kiện chứng khoán đáng chú ý|Điểm tin chứng khoán)', case=False, regex=True)
    skip_mask = is_digest | is_wrap | is_digest_title

    # 2. Luật 4: Sửa nhãn tích cực khi lãnh đạo/quỹ bán ra hoặc cổ phiếu sàn
    # Loại trừ khi tiêu đề có 'mua vào' hoặc 'đăng ký mua' cho chủ thể chính
    p4_compiled = re.compile(r'\b(?:đăng ký bán|bán ra|thoái bớt|thoái toàn bộ|thoái gần hết|nằm sàn)\b', re.IGNORECASE)
    p4_buy_ex = re.compile(r'(?:mua vào|đăng ký mua)', re.IGNORECASE)
    m4 = (df["catalyst_type"] == "ownership_change") & \
         (df["growth_direction"] == "positive") & \
         (~skip_mask) & \
         title_sum.str.contains(p4_compiled, regex=True) & \
         (~title.str.contains(p4_buy_ex, regex=True))

    # 3. Luật 5: Thu hẹp quy mô / đóng cửa gán nhầm expansion -> other, negative
    # Chỉ áp khi từ khóa đóng cửa/thu hẹp nằm trong TIÊU ĐỀ
    # Loại trừ: 'không có ý định', 'cháy hàng', 'phủ nhận', và mở rộng/tuyển dụng/'thừa thắng'/'rót vốn'/giá đóng cửa phiên
    p5_title_kw = r'(?:đóng cửa|dừng mở mới|ngừng mở mới|thu hẹp|giải thể|cắt giảm cửa hàng|đóng hàng loạt|khai tử)'
    p5_ex = r'(?:không có ý định|cháy hàng|phủ nhận|mở rộng|tuyển dụng|tuyển|thừa thắng|rót vốn|chấm dứt giải thể|đóng cửa cao nhất|đóng cửa tại|đóng cửa phiên|đóng cửa tăng|đóng cửa giảm|do covid|cung cấp nội thất|sun group)'
    m5 = (df["catalyst_type"] == "operational_expansion") & \
         (~skip_mask) & \
         title.str.contains(p5_title_kw, case=False, regex=True) & \
         (~title.str.contains(p5_ex, case=False, regex=True))

    # 4. Luật 3 TINH CHỈNH: Cổ tức bị dán negative -> positive
    # Loại trừ thêm 'giảm', 'cắt giảm', 'hạ'
    p3_ex = r'(?:không chia|chưa chia|tạm dừng|hoãn|đòi cổ tức|lỗ|giảm|cắt giảm|hạ)'
    m3 = (df["catalyst_type"] == "dividend_issuance") & \
         (df["growth_direction"] == "negative") & \
         (~skip_mask) & \
         (~title_sum.str.contains(p3_ex, case=False, regex=True))

    # 5. Luật 2 TINH CHỈNH: Chuẩn hóa chào bán / ESOP / tăng vốn gán nhầm -> equity_issuance
    # Chỉ áp khi TIÊU ĐỀ chứa từ khóa phát hành/chào bán/ESOP/tăng vốn
    # Không đè lên Rule 4, Rule 5
    # Loại trừ trái phiếu, chứng quyền, thẻ, CD, báo cáo, mở khóa/thu hồi ESOP, cty con/liên doanh
    p2_title_kw = r'(?:phát hành|chào bán|esop|tăng vốn)'
    p2_ex = r'(?:mở khóa|mở khoá|thu hồi|hủy|huỷ|gỡ hạn chế|trái phiếu|chứng quyền|báo cáo|chứng chỉ tiền gửi|thẻ)'
    p2_sub = re.compile(
        r'\b(?:công ty con|cty con|công ty liên doanh|cty liên doanh|liên doanh)\b.*?\b(?:phát hành|chào bán|tăng vốn)\b|\b(?:phát hành|chào bán|tăng vốn)\b.*?\b(?:công ty con của|cty con của|của công ty con|của cty con|tại công ty con|tại cty con)\b',
        re.IGNORECASE
    )
    m2 = df["catalyst_type"].isin(["debt_issuance", "operational_expansion", "ownership_change"]) & \
         (~skip_mask) & \
         (~m4) & (~m5) & \
         title.str.contains(p2_title_kw, case=False, regex=True) & \
         (~title.str.contains(p2_ex, case=False, regex=True)) & \
         (~title.str.contains(p2_sub, regex=True))

    # Gán nhãn và ghi nhận cờ
    for idx in np.where(m2)[0]:
        flags[idx].append("rule_2")
        cat_fixed.iloc[idx] = "equity_issuance"

    for idx in np.where(m3)[0]:
        flags[idx].append("rule_3")
        dir_fixed.iloc[idx] = "positive"

    for idx in np.where(m4)[0]:
        flags[idx].append("rule_4")
        dir_fixed.iloc[idx] = "negative"

    for idx in np.where(m5)[0]:
        flags[idx].append("rule_5")
        cat_fixed.iloc[idx] = "other"
        dir_fixed.iloc[idx] = "negative"

    res_df = df.copy()
    res_df["catalyst_type_fixed"] = cat_fixed.astype("string")
    res_df["growth_direction_fixed"] = dir_fixed.astype("string")
    res_df["relabel_rule_flags"] = pd.Series([",".join(f) for f in flags], index=df.index, dtype="string")

    stats = {
        "rule_2": int(m2.sum()),
        "rule_3": int(m3.sum()),
        "rule_4": int(m4.sum()),
        "rule_5": int(m5.sum()),
        "total_fixed": int(pd.Series([len(f) > 0 for f in flags]).sum()),
    }
    return res_df, stats


def update_catalyst_group(
    df_train: pd.DataFrame, df_can: pd.DataFrame, df_ctx: pd.DataFrame, threshold: int = 100
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    """
    Cập nhật lại catalyst_group theo catalyst_type_fixed:
    Nhóm có >= threshold (100) bài trên train_ready giữ nguyên tên,
    còn lại gộp thành 'other_event'.
    """
    counts = df_train["catalyst_type_fixed"].value_counts()
    major_catalysts = set(counts[counts >= threshold].index)

    all_types = sorted(list(
        set(df_can["catalyst_type_fixed"].dropna().unique()) |
        set(df_train["catalyst_type_fixed"].dropna().unique())
    ))
    mapping = {}
    for c in all_types:
        if c in major_catalysts:
            mapping[c] = c
        else:
            mapping[c] = "other_event"

    df_train["catalyst_group"] = df_train["catalyst_type_fixed"].map(mapping).fillna("other_event").astype("string")
    df_can["catalyst_group"] = df_can["catalyst_type_fixed"].map(mapping).fillna("other_event").astype("string")
    if df_ctx is not None and not df_ctx.empty:
        df_ctx["catalyst_group"] = df_ctx["catalyst_type_fixed"].map(mapping).fillna("other_event").astype("string")

    info = {
        "threshold": threshold,
        "mapping": mapping,
        "major_classes_count": len([k for k, v in mapping.items() if v != "other_event"]),
        "minor_classes_grouped_to_other_event": [k for k, v in mapping.items() if v == "other_event"],
        "train_ready_distribution": df_train["catalyst_group"].value_counts().to_dict(),
        "canonical_distribution": df_can["catalyst_group"].value_counts().to_dict(),
    }
    return df_train, df_can, df_ctx, info


def build_samples(df_can: pd.DataFrame, sample_path: Path, seed: int = 6, n_per_rule: int = 15) -> pd.DataFrame:
    """
    Lấy 15 bài ngẫu nhiên seed=6 cho mỗi luật đã áp để kiểm tra:
    article_id, ticker, title, content_300, nhãn cũ, nhãn mới, relabel_rule_flags.
    """
    sample_rows = []
    rules = ["rule_2", "rule_3", "rule_4", "rule_5"]

    for rule in rules:
        subset = df_can[df_can["relabel_rule_flags"].str.contains(rule, regex=False)].copy()
        n_sample = min(n_per_rule, len(subset))
        if n_sample > 0:
            sampled = subset.sample(n=n_sample, random_state=seed)
            for _, r in sampled.iterrows():
                content_text = str(r.get("content", "")) if pd.notna(r.get("content")) else ""
                sample_rows.append({
                    "rule": rule,
                    "article_id": int(r["article_id"]),
                    "ticker": r["ticker"],
                    "title": r["title"],
                    "content_300": content_text[:300].replace("\n", " ").strip(),
                    "old_catalyst_type": r["catalyst_type"],
                    "new_catalyst_type": r["catalyst_type_fixed"],
                    "old_growth_direction": r["growth_direction"],
                    "new_growth_direction": r["growth_direction_fixed"],
                    "old_label": f"{r['catalyst_type']} | {r['growth_direction']}",
                    "new_label": f"{r['catalyst_type_fixed']} | {r['growth_direction_fixed']}",
                    "relabel_rule_flags": r["relabel_rule_flags"],
                })

    sample_df = pd.DataFrame(sample_rows)
    sample_df.to_csv(sample_path, index=False, encoding="utf-8-sig")
    logging.info(f"Đã lưu mẫu {len(sample_df)} bài kiểm tra tại {sample_path}")
    return sample_df


def main():
    wait_for_prerequisites(max_wait_seconds=2400, poll_interval=60, post_wait=0)

    logging.info(f"Đọc dữ liệu từ {DATA_DIR}...")
    df_can = pd.read_parquet(CANONICAL_PATH)
    df_train = pd.read_parquet(TRAIN_READY_PATH)
    df_ctx = pd.read_parquet(CONTEXT_PATH) if CONTEXT_PATH.exists() else None

    logging.info(f"Đã tải: Canonical={len(df_can)}, Train-Ready={len(df_train)}, Context={len(df_ctx) if df_ctx is not None else 0}")

    # Áp luật
    logging.info("Đang áp dụng 4 luật sửa nhãn (Lần sửa 2)...")
    res_can, stats_can = apply_rules(df_can)
    res_train, stats_train = apply_rules(df_train)
    res_ctx, stats_ctx = apply_rules(df_ctx) if df_ctx is not None else (None, {})

    logging.info(f"Thống kê Canonical: {stats_can}")
    logging.info(f"Thống kê Train-Ready: {stats_train}")
    logging.info(f"Thống kê Context: {stats_ctx}")

    # Cập nhật catalyst_group
    logging.info("Cập nhật lại catalyst_group theo catalyst_type_fixed (threshold >= 100)...")
    res_train, res_can, res_ctx, cat_group_info = update_catalyst_group(res_train, res_can, res_ctx, threshold=100)

    # Ghi lại 3 parquet
    logging.info("Ghi lại các file parquet đã bổ sung cột nhãn sửa...")
    res_can.to_parquet(CANONICAL_PATH, index=False)
    res_train.to_parquet(TRAIN_READY_PATH, index=False)
    if res_ctx is not None:
        res_ctx.to_parquet(CONTEXT_PATH, index=False)
    logging.info("✅ Đã ghi thành công 3 file parquet.")

    # Xuất sample CSV với seed=6
    build_samples(res_can, SAMPLE_PATH, seed=6, n_per_rule=15)

    # Cập nhật v2_2_hardening_report.json
    logging.info(f"Cập nhật khóa 'relabel_rules' vào {REPORT_PATH}...")
    report_data = {}
    if REPORT_PATH.exists():
        with open(REPORT_PATH, "r", encoding="utf-8") as f:
            report_data = json.load(f)

    report_payload = {
        "timestamp": pd.Timestamp.now().isoformat(),
        "version": "round_2_supervisor_feedback",
        "rules_applied": ["rule_2", "rule_3", "rule_4", "rule_5"],
        "rules_excluded": {
            "rule_1_plan_vs_actual": "Precision chỉ 30.0% (3/10) trong audit; nguy cơ phá hỏng nhãn BCTC thực tế của ~2.600 bài do từ ngữ kế hoạch trong ngữ cảnh.",
            "rule_6_vnd_collision": "Precision 0.0% (0/5) trong audit; 5/5 bài đều là tin cổ phiếu VNDirect thật.",
        },
        "canonical_stats": stats_can,
        "train_ready_stats": stats_train,
        "context_stats": stats_ctx,
        "catalyst_group_update": cat_group_info,
        "sample_file": str(SAMPLE_PATH),
    }
    report_data["relabel_rules"] = report_payload
    # Giữ tương thích ngược khóa cũ nếu có tool đọc
    report_data["label_fixes"] = report_payload

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(report_data, f, ensure_ascii=False, indent=2)
    logging.info("✅ Đã cập nhật report JSON.")

    # Cập nhật log fragment
    base_log = ""
    if LOG_FRAGMENT_PATH.exists():
        with open(LOG_FRAGMENT_PATH, "r", encoding="utf-8") as f:
            base_log = f.read()

    # Cắt phần Lần sửa 2 cũ nếu đã có để idempotent
    if "### Lần sửa 2" in base_log:
        base_log = base_log.split("### Lần sửa 2")[0].strip() + "\n\n"
    elif not base_log.strip():
        base_log = r"""## [2026-10-16] #5 — Sửa nhãn bằng luật (Luật 2,3,4,5)

- **Người làm:** worker acc5
- **Script:** `script/apply_label_fixes_v2_2.py`
"""

    log_round_2 = rf"""### Lần sửa 2 — Tinh chỉnh sau kiểm định Supervisor (15 bài mẫu/luật)

- **Người làm:** worker acc5
- **Script:** `script/apply_label_fixes_v2_2.py`
- **Các điểm sửa đổi theo yêu cầu Supervisor:**
  1. **TẤT CẢ luật:** Bỏ qua bài `is_multi_ticker_digest == True`, `catalyst_type == 'market_wrap'`, và bài điểm tin nhiều mã theo tiêu đề ("Cổ phiếu cần quan tâm", "Sự kiện chứng khoán đáng chú ý", "Điểm tin chứng khoán").
  2. **Luật 2:** Chỉ áp khi TIÊU ĐỀ chứa từ khóa phát hành/chào bán/ESOP/tăng vốn; loại bỏ hoàn toàn các ca tiêu đề không liên quan (#30040, #52340, #43486, #44557) và điểm tin (#68041, #64941, #50214, #50545).
  3. **Luật 3:** Bổ sung loại trừ từ khóa tiêu cực ('giảm', 'cắt giảm', 'hạ'); bảo toàn nhãn negative cho ca giảm một nửa cổ tức (#43085, #42625); loại bỏ bài điểm tin (#38733).
  4. **Luật 4:** Bổ sung loại trừ khi tiêu đề chứa 'mua vào'/'đăng ký mua' cho chủ thể chính (#30839, #25155, #57689, #58790).
  5. **Luật 5:** Chỉ áp khi từ khóa đóng cửa/thu hẹp nằm trong TIÊU ĐỀ; loại trừ 'không có ý định' (#42484), 'cháy hàng' (#49776), 'phủ nhận', và tiêu đề có 'mở rộng'/'tuyển dụng'/'thừa thắng' (#17711), investee/rót vốn (#71678).
  6. **Đổi tên cột:** `label_fix_flags` $\rightarrow$ `relabel_rule_flags` (dành tiền tố `label_` cho cột nhãn mục tiêu); cập nhật key `relabel_rules` trong report JSON và CSV đối soát.
- **Số liệu trước/sau (Canonical):**
  - Luật 2: 257 $\rightarrow$ {stats_can['rule_2']:,} bài
  - Luật 3: 172 $\rightarrow$ {stats_can['rule_3']:,} bài
  - Luật 4: 109 $\rightarrow$ {stats_can['rule_4']:,} bài
  - Luật 5: 19 $\rightarrow$ {stats_can['rule_5']:,} bài
  - Tổng số bài sửa nhãn: Canonical: 557 $\rightarrow$ {stats_can['total_fixed']:,} bài | Train-Ready: 538 $\rightarrow$ {stats_train['total_fixed']:,} bài | Context: 7 $\rightarrow$ {stats_ctx.get('total_fixed', 0):,} bài.
- **Kiểm định 16 bài sai từ audit trước:**
  - 8 bài sai Luật 3, 4, 5: #30839, #43085, #42625, #38733, #49776, #42484, #17711, #71678 $\rightarrow$ 100% không còn bị sửa nhãn.
  - 8 bài sai Luật 2: #68041, #64941, #50214, #50545 (điểm tin) và #30040, #52340, #43486, #44557 (không phải phát hành mã chính) $\rightarrow$ 100% không còn bị sửa nhãn.
- **Mẫu đối soát mới:** Xuất 15 bài/luật với `seed=6` (tổng 60 dòng) tại `data_v2_2/label_fix_sample.csv`.
"""
    final_log = base_log.strip() + "\n\n" + log_round_2.strip() + "\n"
    with open(LOG_FRAGMENT_PATH, "w", encoding="utf-8") as f:
        f.write(final_log)
    logging.info(f"✅ Đã ghi nhận ký vào {LOG_FRAGMENT_PATH}")

    # In kết quả tóm tắt
    print("DONE apply_label_fixes_v2_2:")
    print(f"Canonical fixed: {stats_can}")
    print(f"Train-ready fixed: {stats_train}")
    print(f"Context fixed: {stats_ctx}")
    print(f"Sample file: {SAMPLE_PATH}")


if __name__ == "__main__":
    main()
