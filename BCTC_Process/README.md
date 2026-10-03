# THƯ MỤC LƯU TRỮ VÀ NHẬT KÝ THỰC NGHIỆM BCTC_PROCESS

Thư mục này lưu trữ toàn bộ lịch sử phát triển, mã nguồn thử nghiệm, bộ dữ liệu thực nghiệm, báo cáo so sánh chất lượng và tài liệu kỹ thuật qua **8 giai đoạn** xây dựng hệ thống khai phá Báo cáo tài chính (BCTC) niêm yết tại Việt Nam.

---

## 📑 Danh mục Tài liệu Tổng kết Nghiên cứu & Sản xuất

1. **[BAO_CAO_QUA_TRINH_THUC_NGHIEM_PIPELINE_BCTC.docx](BAO_CAO_QUA_TRINH_THUC_NGHIEM_PIPELINE_BCTC.docx)**: Báo cáo kỹ thuật định dạng Microsoft Word toàn diện và chuyên nghiệp, tổng hợp đầy đủ từ nghiên cứu thực nghiệm đến vận hành cụm phân tán quy mô lớn 22 mã cổ phiếu.
2. **[EXPERIMENTATION_LOG_AND_EVOLUTION.md](EXPERIMENTATION_LOG_AND_EVOLUTION.md)**: Toàn văn nhật ký thực nghiệm chi tiết 8 giai đoạn theo định dạng Markdown.
3. **[06_Phase6_Distributed_Cluster_and_Scaling/PHASE_6_TO_8_CLUSTER_AND_PRODUCTION_REPORT.md](06_Phase6_Distributed_Cluster_and_Scaling/PHASE_6_TO_8_CLUSTER_AND_PRODUCTION_REPORT.md)**: Báo cáo kỹ thuật chuyên sâu về kiến trúc cụm phân tán, tối ưu hóa GPU RTX 5060 Ti 16GB, và thích ứng đặc thù kế toán ngân hàng (Thông tư 49/2014/TT-NHNN).

---

## 🗂️ Cấu trúc Phân mục theo Thời gian (8 Giai đoạn)

```
BCTC_Process/
│
├── 01_Phase1_Initial_Crawler_and_Database/
│   ├── crawler_Data/                # Crawler giá cổ phiếu, vĩ mô, tin tức, SQLite DB
│   ├── run_daily_crawl.sh           # Script cào dữ liệu định kỳ
│   ├── run_pipeline.py / .sh        # Pipeline sơ khởi
│   ├── merge_datasets.py            # Hợp nhất dữ liệu đa kênh
│   ├── Dockerfile / .github/        # Container & CI/CD cũ
│   └── Database_description.png     # Sơ đồ thực thể CSDL
│
├── 02_Phase2_VLM_Prototyping/
│   ├── test_qwen_vl_pdf.py          # Thử nghiệm OCR 1 trang PDF qua Ollama
│   ├── test_full_quarter_qwen_vl.py # Thử nghiệm bóc tách toàn quý
│   └── build_full_and_summary.py    # Prototype sinh full_text và summary
│
├── 03_Phase3_Model_Comparison_and_Benchmarking/
│   ├── extract_full_quarter_qwen.py   # Benchmark Qwen2.5-VL:7B
│   ├── extract_full_quarter_gemma3.py # Benchmark Gemma-3-Vision
│   ├── run_smart_v2_pipeline.py       # Pipeline v2 bóc tách phần mục
│   ├── smart_financial_pipeline.py    # Kiểm thử regex tài chính
│   └── Test_model.py                  # Kiểm tra latency và GPU
│
├── 04_Phase4_Accounting_Audit_and_Validation_Iterations/
│   ├── evaluation_iteration_00.md / .json # Đánh giá Baseline (FAIL)
│   ├── evaluation_iteration_01.md / .json # Đánh giá cải tiến (VƯỢT CHUẨN)
│   ├── evaluation_iteration_02.md         # Đánh giá Multi-Sector (PRODUCTION READY)
│   ├── FINAL_PIPELINE_REPORT.md           # Báo cáo tổng kết nghiệm thu
│   ├── latest_evaluation.md / .json       # Bản ghi đánh giá tổng hợp
│   ├── tests/                             # Bộ kiểm thử hồi quy TDD
│   └── generate_bctc_process_docx.py      # Script tự động sinh báo cáo Word DOCX
│
├── 05_Phase5_Scan_Audit_Evidence_Assets/
│   ├── q1_p33.png                   # Bằng chứng Thuyết minh Tiền HPG Q1
│   ├── q3_p3.png, q3_p4.png, q3_p5.png # Bằng chứng CĐKT, KQKD, LCTT HPG Q3
│   └── q4_p3.png, q4_p4.png, q4_p5.png # Bằng chứng lỗi in ấn gốc 49.95B HPG Q4
│
├── 06_Phase6_Distributed_Cluster_and_Scaling/
│   └── PHASE_6_TO_8_CLUSTER_AND_PRODUCTION_REPORT.md # Báo cáo cụm phân tán và sản xuất quy mô lớn
│
└── 07_Phase7_Universal_Semantic_Summary_and_Zero_Corruption/
    ├── UNIVERSAL_SEMANTIC_SUMMARY_PIPELINE.md # Báo cáo kiến trúc tóm tắt ngữ nghĩa toàn diện & triệt tiêu số 0 ảo
    ├── README.md                              # Tổng hợp danh mục mã nguồn & báo cáo kiểm toán
    ├── scripts/                               # Toàn bộ script vận hành batch summary & API connector
    └── evaluations/                           # Báo cáo kiểm toán độc lập PC_Bang & Lap_Nam
```

---

## 🚀 Engine Sản xuất & Dữ liệu Nghiệm thu Hoàn tất
- **Mã nguồn vận hành chính thức:** `D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\`
- **Dữ liệu đầu ra 26 mã cổ phiếu (676 kỳ BCTC hoàn hảo 100%):**
  - **PC_Bang (22 mã - 572 kỳ):** `D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Theo_Ma\PC_Bang\`
  - **Lap_Nam (4 mã - 104 kỳ):** `D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Theo_Ma\Lap_Nam\`
- **GitHub Repository & Branch:** [`https://github.com/Lilkremxxxx/Capstone_Project_FPT.git`](https://github.com/Lilkremxxxx/Capstone_Project_FPT.git) (Branch: `crawl_bctc`)

