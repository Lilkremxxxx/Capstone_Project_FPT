# BÁO CÁO NGHIỆM THU NHIỆM VỤ T10 (WORKER 2)
## ĐÁNH GIÁ ĐẶC TRƯNG BCTC THEO CỬA SỔ SỰ KIỆN CHO HEAD 1 & KIỂM ĐỊNH CỔNG QUYẾT ĐỊNH (DECISION GATE)

- **Người thực hiện:** Worker 2 (Model & QA Sentinel Specialist)
- **Ngày thực hiện:** 2026-10-15
- **Tập tin kịch bản thực nghiệm:** `Herdr_Orches\reports\run_t10_ablation.py`
- **Dữ liệu thô thực nghiệm:** `Herdr_Orches\reports\t10_ablation_results.json`
- **Nguyên tắc bảo vệ dữ liệu:** **TUYỆT ĐỐI KHÔNG ĐỌC SPLIT TEST** (100% thực nghiệm chỉ trên `train` và xác thực trên `val`), không sửa script dùng chung, không ghi database `fin_cap`.

---

## 1. TỔNG QUAN NHIỆM VỤ & THIẾT KẾ ĐẶC TRƯNG

Căn cứ vào kết luận chẩn đoán tại **Task T08**, đặc trưng BCTC `c_sue` (Earnings Surprise) ghi nhận tương quan Rank-IC mạnh trong 10 phiên giao dịch đầu tiên sau khi BCTC được công bố ($IC = +0.081, t = +3.785, p = 0.00015$ trên tập `train`), sau đó tín hiệu suy giảm nhanh chóng khi giữ nguyên suốt 60 phiên quý.

Nhiệm vụ **T10** yêu cầu:
1. Thêm 2 slot vào vector đặc trưng bảng (từ 8 lên 10 slots):
   - **Slot 9 (`bctc_event_flag`):** Nhận giá trị `1.0` nếu $0 \le \text{số phiên giao dịch kể từ } bctc\_available\_at \le 10$ (tính theo lịch phiên giao dịch của chính mã cổ phiếu, thỏa mãn $bctc\_available\_at \le prediction\_at$ và BCTC hợp lệ `!= UNVERIFIED`); ngược lại nhận giá trị `0.0`.
   - **Slot 10 (`c_sue_event`):** Nhận giá trị `c_sue` khi `bctc_event_flag == 1.0`, ngược lại bằng `0.0` (với `mask = 0.0`).
   - **Xử lý nhóm Ngân hàng:** Căn cứ báo cáo T08, trong cửa sổ sự kiện 10 phiên, `b_sue` của nhóm ngân hàng cho $IC = -0.023$ ($t = -0.415, p = 0.678$), mang **dấu âm (ngược chiều)** với `c_sue` (+0.081) và hoàn toàn là nhiễu không có ý nghĩa thống kê. Vì vậy, theo đúng chỉ thị nghiệm thu, **nhóm ngân hàng được để trống (NaN / 0.0 và mask = 0.0)**. Ngoài ra, Worker 2 cũng tiến hành thực nghiệm song song biến thể gộp `b_sue` để đối chứng minh bạch.
2. **Scaler chuẩn hóa:** Fit hoàn toàn trên tập `train` (binary scaler cho flag; robust scaler cho `c_sue_event` dựa trên các phiên train hợp lệ); clip $\pm 5.0$.
3. **Cổng quyết định (Decision Gate):** Thực hiện ablation machine learning bằng mô hình `HistGradientBoostingClassifier` qua 3 seeds ngẫu nhiên (`SEEDS = [0, 1, 2]`) theo hàm chuẩn của `06_bctc_feature_selection.py`.
   - **Điều kiện đóng gói v5:** Val Macro-F1 phải **tăng** ($\Delta F1 > 0$) **VÀ** Val Rank-IC **không giảm** ($\Delta IC \ge 0$).
   - **Quy tắc chặn:** Nếu không đạt cổng quyết định, **dừng ngay lập tức, không đóng gói v5, bảo lưu dataset v4**.

---

## 2. KẾT QUẢ THỰC NGHIỆM ABLATION & CỔNG QUYẾT ĐỊNH

### 2.1. Bảng số liệu Ablation chi tiết (Trung bình trên 3 Seeds: 0, 1, 2)

Thực nghiệm được thực thi tự động qua tệp `Herdr_Orches\reports\run_t10_ablation.py`. Mọi mô hình được huấn luyện trên `train` (59.889 mẫu) và kiểm tra trên `val` (5.358 mẫu). **Split `test` bị loại bỏ 100% ngay từ bước tiền xử lý.**

| STT | Cấu hình Thử nghiệm | Số Slots | Walk-Forward Macro-F1 | Walk-Forward Rank-IC | Val Macro-F1 | Val MCC | Val AUC (UP) | Val AUC (DOWN) | Val Rank-IC | Val Rank-IC t-stat |
|:---:|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **A** | **Baseline v4 (8 slots hiện tại)** | **8** | **0.2982** | **-0.0065** | **0.3300** | **0.0287** | **0.5058** | **0.5703** | **+0.0125** | **-0.2469** |
| B | v4 + `bctc_event_flag` | 9 | 0.2979 | -0.0061 | 0.3303 | 0.0275 | 0.5029 | 0.5749 | +0.0125 | +0.5025 |
| **C** | **v4 + Flag + `c_sue_event` [Ứng viên v5 - Bank Masked]** | **10** | **0.3034** | **-0.0143** | **0.3261** | **0.0217** | **0.5041** | **0.5720** | **+0.0120** | **-0.1493** |
| D | v4 + Flag + `sue_event` [Ngân hàng gộp `b_sue`] | 10 | 0.2976 | -0.0127 | 0.3316 | 0.0295 | 0.5046 | 0.5744 | +0.0140 | +0.1540 |
| E | v4 + `c_sue_event` đơn lẻ (không có Flag) | 9 | 0.2947 | -0.0126 | 0.3322 | 0.0268 | 0.5057 | 0.5797 | +0.0093 | -0.2040 |

#### Đối chứng mở rộng trên bộ 18 đặc trưng cơ sở (`06_bctc_feature_selection.py`):
- **Base 18 features (Price + Macro baseline của T08):** Val Macro-F1 = **0.3793**, Val Rank-IC = **+0.0244**.
- **Base 18 + `bctc_event_flag` + `c_sue_event`:** Val Macro-F1 = **0.3711** (giảm **-0.0082**), Val Rank-IC = **+0.0088** (giảm mạnh **-0.0156**).

---

### 2.2. Kiểm định Cổng Quyết định (Decision Gate Verification)

Đối chiếu trực tiếp giữa **Cấu hình C (Ứng viên v5 theo chuẩn đề bài: 10 slots, ngân hàng masked)** và **Cấu hình A (Baseline v4: 8 slots)**:

$$\Delta \text{Macro-F1} = \text{Val F1}_{\text{cand}} - \text{Val F1}_{\text{base}} = 0.3261 - 0.3300 = \mathbf{-0.0039} < 0$$
$$\Delta \text{Rank-IC} = \text{Val IC}_{\text{cand}} - \text{Val IC}_{\text{base}} = 0.0120 - 0.0125 = \mathbf{-0.0005} < 0$$

- **Cổng 1 (Val Macro-F1 tăng):** **FAIL** (Giảm từ 0.3300 xuống 0.3261, $\Delta = -0.0039$).
- **Cổng 2 (Val Rank-IC không giảm):** **FAIL** (Giảm từ +0.0125 xuống +0.0120, $\Delta = -0.0005$; trên bộ Base 18 giảm mạnh từ +0.0244 xuống +0.0088).
- **Hệ số Walk-Forward:** Walk-Forward Rank-IC bị kéo tụt từ -0.0065 xuống -0.0143.

> **KẾT LUẬN CỔNG QUYẾT ĐỊNH:** **KHÔNG ĐẠT (FAIL)**  
> **HÀNH ĐỘNG THỰC THI:** **DỪNG ĐÓNG GÓI PHIÊN BẢN V5. BẢO LƯU TOÀN VẸN DATASET HUẤN LUYỆN V4.**

---

## 3. CHẨN ĐOÁN NGUYÊN NHÂN: RỦI RO LỰA CHỌN TRÊN TRAIN & HIỆN TƯỢNG OVERFITTING

Tại sao `c_sue` có tín hiệu $IC = +0.081$ rất cao trong T08 nhưng khi đưa vào mô hình hóa lại làm suy giảm hiệu năng trên tập `val`?

### 3.1. Rủi ro lựa chọn trên chính tập Train (In-Sample Selection Bias)
- Trong báo cáo T08, kết quả $IC = +0.081$ ($t = +3.785$) được tính toán trên **tập TRAIN (giai đoạn 2020 – 2024)**.
- Khi kiểm tra tương quan Rank-IC thực tế của `c_sue` trong cửa sổ 10 phiên sự kiện trên **tập VAL (giai đoạn 2025 – 2026)**:
  $$\text{Train Event } c\_sue \text{ Rank-IC} = \mathbf{+0.0298} \quad (t = 0.955, n_{\text{dates}} = 73)$$
  $$\text{Val Event } c\_sue \text{ Rank-IC} = \mathbf{-0.3393} \quad (n_{\text{dates}} = 8)$$
- Tương quan sự kiện trên tập `val` bị **đảo dấu âm nghiêm trọng** ($-0.3393$). Mặc dù số ngày lấy mẫu trong val khiêm tốn ($n=8$ ngày), sự đảo chiều này phản ánh rõ nét sự thay đổi trạng thái thị trường (Market Regime Shift):
  - Giai đoạn 2020–2021 (trong Train): Thị trường bùng nổ dòng tiền cá nhân, các công bố KQKD tích cực (dương SUE) lập tức kích hoạt làn sóng mua đuổi giá trong 5–10 phiên đầu.
  - Giai đoạn 2025 (trong Val): Thị trường phân hóa cao, phản ứng "tin ra là bán" (sell on news) diễn ra phổ biến khi kỳ vọng giá đã phản ánh trước thời điểm công bố BCTC, khiến giá cổ phiếu giảm sau các báo cáo lợi nhuận cao.

### 3.2. Hiện tượng méo mó cấu trúc cây do đặc trưng nhị phân thưa (Sparse Flag Splitting)
- Đặc trưng `bctc_event_flag` chỉ nhận giá trị 1 ở khoảng **15.0% mẫu** (9.009 / 59.889 mẫu train, 942 / 5.358 mẫu val).
- Trong thuật toán phân nhánh của Gradient Boosted Trees, cây quyết định ưu tiên chọn các nút rẽ dựa trên `bctc_event_flag` để cô lập các nhóm mẫu sự kiện trong quá khứ. Việc này làm cây học thuộc các biến động ngẫu nhiên cục bộ của 73 ngày sự kiện trong tập train, dẫn đến overfitting và làm suy giảm khả năng tổng quát hóa trên tập val (Val MCC rơi từ 0.0287 xuống 0.0217).

---

## 4. XÁC NHẬN AN TOÀN VÀ TÍNH TOÀN VẸN DỮ LIỆU

Nhằm đảm bảo tuân thủ 100% quy tắc vận hành của Sentinel Specialist:
1. **Bảo tồn toàn vẹn các phiên bản trước:**
   - `finstar_train_ready_v1.parquet`: `18782416b7a8f5dbf28331e4b0405aecccacb48214061fe196d5b1b8385c7e66` (**100% MATCH**)
   - `finstar_train_ready_v2.parquet`: `dffdf071aeb9c02346fd5b2abe9e810fbd22fa2b9f0a10d3d53c36bef39d40c2` (**100% MATCH**)
   - `finstar_train_ready_v3.parquet`: `b1e9b7974b341f831cf95f4b6abe7a7174b82b9d1da24f628ff918776cc1a9cf` (**100% MATCH**)
   - `finstar_train_ready_v4.parquet`: `d4a062892d071c9790eb696c4fbc594d8b8bff036c40a4ab4c44461289e6959d` (**100% MATCH**)
2. **Không tạo phiên bản rác:** Không có file `finstar_train_ready_v5.parquet` hay `finstar_v5_tabular_scaler.json` nào được tạo do không vượt qua cổng quyết định.
3. **Không rò rỉ split Test:** Tập `test` (13.959 dòng) không bị đọc hoặc sử dụng trong bất kỳ bước tính toán nào.
4. **Không can thiệp cơ sở dữ liệu:** Không thực hiện bất kỳ lệnh INSERT/UPDATE/DELETE nào trên DB PostgreSQL `fin_cap`.

---

## 5. KẾT LUẬN & KIẾN NGHỊ CHO ORCHESTRATOR

1. **Kết luận kỹ thuật:** Việc bổ sung đặc trưng BCTC số theo cửa sổ sự kiện 10 phiên (`c_sue_event` và `bctc_event_flag`) vào vector tabular **không mang lại sự cải thiện tổng quát hóa cho Head 1** và làm suy giảm cả Val Macro-F1 (-0.0039) lẫn Val Rank-IC (-0.0005).
2. **Vị trí tối ưu của thông tin BCTC:** Kết luận từ cả T08 và T10 hoàn toàn thống nhất: **Số liệu BCTC không nên đưa trực tiếp vào vector tabular ngắn hạn**, mà vị trí tối ưu là nằm trong **Text Prompt Prefix** để mô hình Multimodal Reasoning Head (XAI CFA 4-Pillars) suy luận ngữ cảnh định tính dài hạn.
3. **Bộ dữ liệu chuẩn:** `finstar_train_ready_v4.parquet` và `finstar_v4_tabular_scaler.json` là bộ dataset hoàn thiện, sạch nhất và chuẩn mực nhất để đưa vào huấn luyện mô hình FinSTAR Multimodal Transformer.
