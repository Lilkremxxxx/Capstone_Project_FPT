# PIPELINE TẠO GROUND TRUTH ĐA PHƯƠNG THỨC CHO DỰ ÁN FINSTAR
## Vietnam Multimodal Financial Forecasting & Evidence-Grounded XAI

> **Thư mục làm việc:** `D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler` (trước đây là `Ground_truth`)  
> **Cơ sở dữ liệu Production:** `PostgreSQL 100.82.138.69:5432/fin_cap`  
> **Mục tiêu:** Xây dựng tập dữ liệu huấn luyện và kiểm định chuẩn mực (Ground Truth Dataset) cho mô hình Transformer đa nhiệm FinSTAR (Backbone Qwen2.5-1.5B), bao gồm:
> 1. **Nhãn định lượng ($y$):** Hướng giá 5 phiên tới ($UP / DOWN / FLAT$) và Lợi suất vượt trội ($Excess\_Return_{5d}$).
> 2. **Nhãn văn bản giải trình ($T_{\text{expl}}$):** Luận giải tài chính chuẩn CFA bám sát 100% dữ kiện thực tế từ BCTC Quý, Tin tức, ESG và Kỹ thuật có gắn mã nguồn gốc (`[SRC: ...]`).

---

## 1. CẤU TRÚC THƯ MỤC VÀ TÀI LIỆU CÁC PHASE

```
finstar/ (trước đây là thư mục Ground_truth)
├── README.md                                          # Tài liệu tổng quan kiến trúc
├── Phases/                                            # Hồ sơ chi tiết từng phase (Công thức, Lưu ý, Tiêu chí)
│   ├── Phase_1_Skeleton_and_Labeling.md               # Phase 1: Khung thời gian & Bộ nhãn định lượng
│   ├── Phase_2_Multimodal_PIT_Alignment.md            # Phase 2: Ghép nối Point-in-Time 4 nguồn dữ liệu
│   ├── Phase_3_XAI_Evidence_Explanation_Synthesis.md   # Phase 3: Tổng hợp Ground Truth giải trình có bằng chứng
│   └── Phase_4_Packaging_Validation_and_Quality_Audit.md # Phase 4: Đóng gói Parquet, Chia tập & Audit không rò rỉ
├── scripts/                                           # Mã nguồn thực thi tự động hóa
│   ├── 01_build_skeleton_and_labels.py
│   ├── 02_multimodal_pit_join.py
│   ├── 03_synthesize_xai_explanations.py
│   └── 04_package_and_audit.py
├── data/                                              # Dữ liệu xuất ra qua từng phase
└── reports/                                           # Báo cáo nghiệm thu & phân bổ dữ liệu
```

---

## 2. BẢN ĐỒ TIẾN ĐỘ TRIỂN KHAI (IMPLEMENTATION ROADMAP)

| Phase | Nhiệm vụ chính | Trạng thái | Đầu ra |
|:---:|---|:---:|---|
| **Phase 1** | Dựng khung thời gian 1.684 phiên x 48 mã; tính chuỗi giá điều chỉnh PIT, Excess Return 5d, nhãn hướng giá kèm deadband $\pm 1\%$. | 🔄 Đang triển khai | `data/01_labels_skeleton.parquet` |
| **Phase 2** | Ghép nối dữ liệu 4 nguồn (BCTC TT96 lag, News 15:00 ATO, ESG 30/04 lag, OHLCV [60, 5], Macro PIT 14:45). | ⏳ Chờ Phase 1 | `data/02_multimodal_features.parquet` |
| **Phase 3** | Rút trích Fact Sheet từ DB, lắp khung lập luận CFA 4 trụ cột, sinh văn bản XAI và kiểm toán kế toán 0-hallucination. | ⏳ Chờ Phase 2 | `data/03_groundtruth_explanations.parquet` |
| **Phase 4** | Chia tập Walk-forward, đóng gói Canonical Parquet và chạy bộ kiểm định rò rỉ (Leakage Truncation Test). | ⏳ Chờ Phase 3 | `data/finstar_train_ready_v1.parquet` |
