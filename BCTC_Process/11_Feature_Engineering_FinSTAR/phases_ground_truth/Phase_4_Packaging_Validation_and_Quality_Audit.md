# PHASE 4: ĐÓNG GÓI, CHIA TẬP VÀ KIỂM ĐỊNH RÒ RỈ ĐỘC LẬP (PACKAGING & AUDIT)

> **Mục tiêu:** Hợp nhất toàn bộ nhãn và đặc trưng đa phương thức thành tập dữ liệu chuẩn hóa cuối cùng (`Canonical Parquet`), thực hiện phân chia tập theo thời gian có đệm cách ly (Embargo), và chạy bộ test tự động kiểm tra rò rỉ trước khi nạp vào PyTorch DataLoader của mô hình FinSTAR.

---

## 1. PHÂN CHIA TẬP DỮ LIỆU THEO DÒNG THỜI GIAN (WALK-FORWARD SPLITS)

Trong chuỗi thời gian tài chính, **tuyệt đối không chia ngẫu nhiên (Random K-Fold)** vì sẽ gây rò rỉ nghiêm trọng thông tin tương lai sang quá khứ.

### Cấu hình phân chia:
- **Tập Huấn luyện (Train Split):** Từ `02/01/2020` đến `31/12/2024` (~55.000 mẫu).
- **Vùng đệm cách ly 1 (Embargo Buffer):** 5 phiên giao dịch đầu tháng 01/2025 (loại bỏ khỏi tập train để không rò rỉ lợi suất $T+5$).
- **Tập Hiệu chỉnh (Validation Split):** Từ `06/01/2025` đến `30/06/2025` (~5.100 mẫu).
- **Vùng đệm cách ly 2 (Embargo Buffer):** 5 phiên giao dịch đầu tháng 07/2025.
- **Tập Kiểm thử độc lập (Test Split):** Từ `07/07/2025` đến cuối dữ liệu năm `2026` (~14.300 mẫu).

---

## 2. CẤU TRÚC ĐÓNG GÓI CANONICAL PARQUET (`finstar_train_ready_v1.parquet`)

Mỗi dòng đại diện cho 1 quan sát $(i, t)$ bao gồm:

| Nhóm trường | Tên cột | Kiểu dữ liệu | Ý nghĩa |
|---|---|---|---|
| **Định danh** | `sample_id` | `str` | Khóa chính: `{ticker}_{YYYYMMDD}` |
| | `ticker` | `str` | Mã cổ phiếu (48 mã) |
| | `date` | `date` | Ngày phiên giao dịch $t$ |
| | `split` | `str` | `train` / `val` / `test` / `embargo` |
| **Nhãn (Target)** | `label_direction` | `int8` | `1` (UP), `0` (DOWN), `-1` (FLAT) |
| | `label_excess_return_5d` | `float32` | Lợi suất vượt trội so với thị trường 5 phiên tới (%) |
| | `label_abnormal_return_5d` | `float32` | Lợi suất bất thường theo CAPM (%) |
| | `ground_truth_explanation` | `text` | Văn bản giải trình chuẩn CFA có mã `[SRC: ...]` |
| **Đặc trưng Số** | `ohlcv_window` | `list[list[float]]` | Mảng $60 \times 5$ (tensor đầu vào nhánh patch) |
| | `bctc_tabular` | `list[float]` | 8 chỉ tiêu tài chính quý gần nhất |
| | `macro_tabular` | `list[float]` | 12 biến vĩ mô PIT tại 14:45 |
| | `esg_tabular` | `list[float]` | 25 chỉ tiêu ESG định lượng & điểm số |
| | `news_tabular` | `list[float]` | 10 float scalars số học kế toán từ tin tức |
| | `tabular_mask` | `list[int8]` | Mặt nạ đánh dấu ô có giá trị thực vs ô khuyết |
| **Văn bản Đầu vào** | `text_prompt_prefix` | `text` | Chuỗi ghép MD&A BCTC + News CFA song ngữ + ESG Context |

---

## 3. BỘ KIỂM ĐỊNH CHẤT LƯỢNG ĐỘC LẬP (VERIFICATION SUITE)

Trước khi nghiệm thu, tập dữ liệu phải vượt qua 4 bài kiểm tra tự động:
1. **Truncation Leakage Test:** Cắt cụt dữ liệu tại ngày ngẫu nhiên $T_{\text{cut}}$, kiểm tra xem có bất kỳ trường đặc trưng hoặc dữ kiện giải trình nào mang dấu thời gian $> T_{\text{cut}}$ hay không $\rightarrow$ **Yêu cầu 0% vi phạm**.
2. **Nan/Inf Check:** Toàn bộ các đặc trưng đưa vào Tabular MLP Head và Patch Projection không chứa giá trị `NaN` hoặc `Inf`.
3. **Class Distribution Check:** Kiểm tra tỷ lệ nhãn `UP` và `DOWN` trên từng tập train, val, test, đảm bảo không có hiện tượng mất cân bằng cực đoan ($> 65\%$).
4. **Token Budget Profile:** Chạy Tokenizer của `Qwen2.5-1.5B` đo phân phối chiều dài token của `text_prompt_prefix` và `ground_truth_explanation`, đảm bảo p99 $\le 1.024$ tokens để train vừa vặn trong VRAM 8GB.

---

## 4. TIÊU CHÍ HOÀN TẤT TOÀN DIỆN
- [ ] Xuất file: `BCTC_Done/finstar/finstar_train_ready_v1.parquet`.
- [ ] Báo cáo nghiệm thu tự động: `BCTC_Process/11_Feature_Engineering_FinSTAR/reports/acceptance_audit_report.md`.
- [ ] Bộ nạp dữ liệu PyTorch: `scripts/finstar/dataset_loader.py` load mượt mà với batch size 8/16.
