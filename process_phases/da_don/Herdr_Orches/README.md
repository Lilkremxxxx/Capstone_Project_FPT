# FinSTAR Multi-Agent Orchestration Hub (via Herdr)
> **Đồ án:** AI Capstone - Trường Đại học FPT (Semester 9)  
> **Dự án:** FinSTAR (Financial Multimodal Small-scale Transformer with Actionable Rationales)  
> **Module:** Trung tâm điều phối Multi-Agent Herdr (`Herdr_Orches`)  
> **Công nghệ:** Herdr 0.9.5 (Agent-Native Terminal Workspace & Multiplexer)

---

## 1. TỔNG QUAN DỰ ÁN & INVENTORY TOÀN BỘ REPOSITORY

Dự án **FinSTAR** là hệ thống AI đa phương thức phục vụ dự báo xu hướng thị trường chứng khoán Việt Nam (48 mã cổ phiếu trọng điểm giai đoạn 2020 – 2026) kết hợp tự động sinh giải trình theo chuẩn phân tích CFA (Evidence-Grounded XAI).

### Cấu trúc các module trong Repository:
| Thư mục / Module | Vai trò & Trách nhiệm kỹ thuật |
|---|---|
| **`BCTC_Crawler/`** | Thu thập và xử lý Báo cáo Tài chính (BCTC) quý. Trích xuất chỉ số kế toán qua VLM (Qwen2.5-VL), kiểm toán phương trình kế toán cân đối TT 200/TT 49 với sai số $0.0$, trích xuất phần MD&A bao phủ 99.4%, xác định ngày công bố đồng thuận (Provider Consensus). |
| **`BCTC_minipc/`** | Phiên bản rút gọn và tài liệu triển khai cào dữ liệu phân tán trên các cụm Mini-PC/Node phụ. |
| **`Capstone_Project_FPT/`** | Chứa pipelines dữ liệu gốc: bộ crawler giá lịch sử (`stock_prices_vnstock.csv`), 12 chỉ báo vĩ mô PIT (`macro_indicators.csv`), ESG (`esg_metrics_yearly.csv`), tin tức tài chính (`news_links.csv`), và mã nguồn mô hình `Test_model.py`. |
| **`Final_Capstone/`** | Kho lưu trữ toàn diện báo cáo, hồ dữ liệu (`Data.md`), các pipeline đã chuẩn hóa (`BCTC_Process`, `BCTN_ESG_Process`, `News_Process`, `OHLCV_MACRO_Process`), cùng paper nghiên cứu và slide bảo vệ. |
| **`data/`** | Chứa các tập đặc trưng bổ sung (`esg_addon_features.csv`, `esg_explain_ground_truth.jsonl`) và log báo cáo. |
| **`Stock_universe.json`** | Rổ 48 cổ phiếu chuẩn hóa đại diện cho 10 ngành kinh tế, có phân bổ nhóm chống thiên kiến sống sót (*Survivorship Bias*: NVL, HAG, CII, ITA, SBT, BVH). |
| **`Herdr_Orches/`** | **Trung tâm điều phối đa tác tử (Multi-Agent Orchestration Hub)** sử dụng Herdr để quản lý song song các tác tử (Crawlers, PIT Builders, XAI Synthesizers, Model Trainers, Sentinel Auditors). |

---

## 2. VAI TRÒ CỦA HERDR TRONG KIẾN TRÚC FINSTAR

[Herdr](https://github.com/herdrdev/herdr) là **Agent-Native Terminal Multiplexer** được viết bằng Rust, thiết kế chuyên biệt để điều phối các AI coding agents (Claude Code, Codex, Cursor, Qwen, Gemini, v.v.):
- **Nhận diện trạng thái tác tử theo thời gian thực:** Tự động phát hiện khi agent đang làm việc (`working`), bị chặn/chờ phản hồi (`blocked`), hoàn thành (`done`), hoặc đang rảnh (`idle`).
- **Phân chia không gian làm việc đa màn hình (Multiplexing):** Tổ chức các giai đoạn pipeline thành các tab và pane độc lập mà không bị xung đột tiến trình.
- **Agent CLI & Socket API:** Cho phép tác tử điều phối (Master Orchestrator) gửi chỉ thị trực tiếp đến các agent con (`herdr agent prompt`), kiểm tra log gần nhất (`herdr agent read`), hoặc chạy kiểm thử tự động.
- **Tiến trình chạy nền bền bỉ (Persistent Daemon):** Server Herdr chạy nền giữ nguyên các phiên làm việc và trạng thái tiến trình dù đóng terminal client.

---

## 3. CẤU TRÚC FOLDER `Herdr_Orches`

```
Herdr_Orches/
├── bin/
│   ├── herdr.exe              # Binary Herdr 0.9.5 standalone cho Windows
│   └── conpty/                # Thư viện ConPTY hỗ trợ Windows Terminal
├── config.toml                # Cấu hình giao diện, theme, tab và agent indicators
├── topology.json              # Bản đồ phân bổ 4 Tab và 8 Pane tác tử FinSTAR
├── orchestrator.js            # Node.js Controller tương tác qua Herdr CLI / Socket
├── orchestrator.py            # Python Controller (hỗ trợ môi trường Conda / PyTorch)
├── herdr.ps1 / herdr.cmd      # CLI wrappers tự động nạp config.toml
├── start_cluster.ps1 / .cmd   # Khởi động cụm Multi-Agent 1-click
├── status_cluster.ps1         # Kiểm tra trạng thái toàn bộ tác tử
├── stop_cluster.ps1           # Dừng an toàn Herdr server daemon
└── README.md                  # Hướng dẫn chi tiết
```

---

## 4. BẢN ĐỒ PHÂN BỔ TÁC TỬ (CLUSTER TOPOLOGY)

Trong file `topology.json`, hệ thống chia thành 4 Tab chuyên trách:

```
┌────────────────────────────────────────────────────────────────────────┐
│                        FinSTAR CLUSTER (HERDR)                         │
├───────────────────┬───────────────────┬──────────────────┬─────────────┤
│ 01_Orchestration  │ 02_Data_Crawlers  │ 03_Ground_Truth  │ 04_Model    │
│  & Sentinel       │                   │  & XAI           │  & Eval     │
├───────────────────┼───────────────────┼──────────────────┼─────────────┤
│ [Pane 1]          │ [Pane 3]          │ [Pane 5]         │ [Pane 7]    │
│ Master            │ BCTC VLM          │ PIT Skeleton     │ FinSTAR     │
│ Orchestrator      │ Crawler (TT 200)  │ Builder (M1-M2)  │ Trainer     │
│                   │                   │                  │             │
│ [Pane 2]          │ [Pane 4]          │ [Pane 6]         │ [Pane 8]    │
│ Sentinel Leakage  │ Market & News     │ XAI CFA Rationale│ Evaluation  │
│ Guard (Auditor)   │ Ingestion (ATO)   │ & Parquet (M3-M4)│ & Backtest  │
└───────────────────┴───────────────────┴──────────────────┴─────────────┘
```

1. **Tab 1: `01_Orchestration_Sentinel`**
   - `Master_Orchestrator`: Giám sát tổng thể các mốc M1–M5, kích hoạt và điều hướng công việc.
   - `Sentinel_Leakage_Guard`: Kiểm toán độc lập 0% future data leakage, kiểm tra tính nhất quán số liệu và chống tẩy xanh.
2. **Tab 2: `02_Data_Crawlers`**
   - `BCTC_VLM_Crawler`: Cào PDF báo cáo tài chính, gọi Qwen2.5-VL bóc tách và đối soát cân đối kế toán.
   - `Market_News_Ingestion`: Cào chuỗi giá OHLCV, 12 biến vĩ mô PIT (mốc 14:45), và tin tức (ATO cut-off 15:00).
3. **Tab 3: `03_Ground_Truth_XAI`**
   - `PIT_Skeleton_Builder`: Xây dựng khung lợi suất vượt trội 5 phiên, nhãn UP/DOWN/FLAT với deadband 1.0%.
   - `XAI_Rationales_Export`: Tự động sinh văn bản giải trình 4 trụ cột CFA có nguồn dẫn `[SRC: ...]`, đóng gói tensor `finstar_train_ready_v1.parquet`.
4. **Tab 4: `04_Model_Training_Eval`**
   - `FinSTAR_Trainer`: Chạy huấn luyện mô hình FinSTAR Multimodal Transformer.
   - `Evaluation_Backtest`: Đo lường độ chính xác dự báo hướng đi, Sharpe Ratio và kiểm thử Walk-Forward.

---

## 5. HƯỚNG DẪN SỬ DỤNG (QUICKSTART)

### Bước 1: Khởi động cụm Multi-Agent (1-Click)
Mở PowerShell tại thư mục `Herdr_Orches`:
```powershell
.\start_cluster.ps1
```
*(Hoặc dùng Command Prompt: `start_cluster.cmd`)*

Lệnh trên sẽ:
1. Nạp `config.toml` chuẩn hóa.
2. Khởi tạo server nền Herdr và nạp bố cục `topology.json`.
3. Mở giao diện TUI Herdr cho phép chuyển đổi giữa các Tab và theo dõi trạng thái các tác tử.

### Bước 2: Kiểm tra trạng thái Cluster
Bất kỳ lúc nào, bạn có thể kiểm tra trạng thái hoạt động:
```powershell
.\status_cluster.ps1
# hoặc:
node orchestrator.js status
```

### Bước 3: Giao tiếp & Ra lệnh cho Agent từ CLI
Bạn có thể dùng Herdr CLI để ra lệnh cho từng agent:
```powershell
# Gửi prompt cho tác tử Sentinel
.\herdr.ps1 agent prompt Sentinel_Leakage_Guard "Chạy kiểm toán rò rỉ dữ liệu lịch sử mốc 2024-12-31" --wait

# Đọc 50 dòng log mới nhất từ BCTC Crawler
.\herdr.ps1 agent read BCTC_VLM_Crawler --lines 50

# Chạy một lệnh PowerShell trực tiếp vào một pane
.\herdr.ps1 pane run <PANE_ID> "python -m pytest tests/"
```

### Bước 4: Dừng cụm Herdr an toàn
```powershell
.\stop_cluster.ps1
```
