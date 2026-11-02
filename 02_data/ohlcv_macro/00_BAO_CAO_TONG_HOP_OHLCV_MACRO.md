# BÁO CÁO LỊCH SỬ THỰC NGHIỆM VÀ TIẾN HÓA PIPELINE DỮ LIỆU GIÁ (OHLCV) VÀ VĨ MÔ (MACRO), 2020 - 2026

**Dự án:** FinSTAR - Khối dữ liệu số 03 "Giá và vĩ mô" (cùng các khối BCTC, tin tức, báo cáo thường niên)
**Mục tiêu:** Xây dựng hai pipeline có kiểm chứng: (1) thu thập, hợp nhất, làm sạch dữ liệu giao dịch 48 cổ phiếu và sinh đặc trưng, nhãn, cửa sổ cho mô hình; (2) thu thập các biến vĩ mô theo quy tắc không nhìn trước tương lai và đo trung thực giá trị của chúng.
**Thư mục mã nguồn và dữ liệu:** `C:\Users\NhatBang\OneDrive\Desktop\finstar\` gồm `ohlcv\`, `macro\`, `db_export\`, `slides\`
**Thời gian cập nhật:** 11 tháng 10 năm 2026 (OHLCV: `ohlcv/out`, seed 20240101; macro: bản bàn giao `macro-1.0.0`)

> **Quy ước thời gian:** các mốc dưới đây lấy từ thời điểm sửa file lần cuối và từ nhật ký trong dự án (giờ địa phương UTC+7). Đó là mốc **hoàn tất** của từng thành phần, không phải giờ bắt đầu. Chỗ nào dự án không ghi lại thì báo cáo ghi "không ghi nhận" và không suy đoán.

---

## 1. TỔNG QUAN TIẾN HÓA VÀ BẢN ĐỒ THỰC NGHIỆM (EXECUTIVE SUMMARY)

Công việc đi qua **9 giai đoạn** từ dữ liệu thô đến bàn giao và kiểm định độc lập:

1. **Thách thức cốt lõi:** dữ liệu giá miễn phí của Việt Nam sai âm thầm (hai nguồn lệch nhau ở hơn 1.000 ô giá mở cửa và hơn 49.000 ô khối lượng). Dữ liệu vĩ mô trong nước (tỷ giá trung tâm, giá xăng) thiếu bản ghi và không có nguồn thứ hai cùng định nghĩa.
2. **Hạn chế của cách làm đơn giản:** dùng một nguồn giá thì không phát hiện được lỗi; điền tiếp (forward-fill) dữ liệu vĩ mô thiếu làm mô hình "biết trước" số chưa công bố; dùng giá điều chỉnh của nhà cung cấp mang yếu tố hậu nghiệm.
3. **Giải pháp:** hợp nhất từng ô giữa hai nguồn độc lập và ghi lý do mọi lần sửa; quy tắc thời điểm 14:45 thực hiện bằng ngày khả dụng (`avail_date`) cho từng dòng; không nội suy, không điền bù; kiểm thử cắt cụt và nhiễu đối kháng; mọi phản hồi gốc lưu kèm SHA-256.
4. **Kết quả OHLCV:** 48 mã x 1.684 phiên = 80.832 dòng (02/01/2020 đến 05/10/2026); 75.672 mẫu có nhãn; 21 đặc trưng; cửa sổ [75.672, 60, 5]; chia tập theo thời gian có đệm 5 phiên.
5. **Kết quả Macro:** 6 nguồn, 16 đặc trưng, **12 đặc trưng đạt ngưỡng phủ 95% và được dùng**; 4 đặc trưng (2 tỷ giá, 2 giá xăng) bị tắt vì phủ 75,65% và 80,76%. Không hạ ngưỡng để giữ đặc trưng.
6. **Kết luận trung thực về giá trị dự báo:** chưa chứng minh được macro giúp dự báo. Mức tăng AUC +0,075 ở fold 2023 khi dùng tỷ giá và xăng thu về +0,005 khi bỏ hai nhóm kém chất lượng; bảng phản ứng ngành không tách khỏi placebo (89/1.888 ô p < 0,05 so với placebo 4,6%).
7. **Tái lập:** chạy lại hai lần cho SHA-256 mọi file đầu ra trùng nhau (OHLCV: 15 file; macro: 30 file ở vòng 3). Kiểm định độc lập ngày 11/10/2026 tái tạo nhãn, cửa sổ, scaler và đặc trưng macro với sai số cỡ 1e-7 đến 1e-8.

---

## 2. NHẬT KÝ THỜI GIAN THEO 9 GIAI ĐOẠN (CHRONOLOGICAL EXPERIMENT LOG)

```
[2026-10-06 05:11 -> 18:41] ──> Phase 1: OHLCV, thu thập 2 nguồn (Vietcap, SSI) và hợp nhất từng ô -> final CSV
[2026-10-06 18:27 -> 18:41] ──> Phase 2: OHLCV, làm sạch point-in-time, 21 đặc trưng, nhãn, cửa sổ, chia tập, nghiệm thu
[2026-10-06 18:32 -> 18:41] ──> Phase 3: OHLCV giai đoạn 2, định giá, tổng hợp năm, event study, thẻ bằng chứng
[2026-10-06 18:49 -> 10-07 14:41] ──> Phase 4: Macro vòng 1, 6 nguồn, quy tắc PIT, 16 đặc trưng, đo giá trị (snapshot 07/10 14:40)
[2026-10-07 14:34 -> 22:26] ──> Phase 5: Macro vòng 2, chẩn đoán SBV (403 lúc 14:35), crawl MOIT, quy tắc Brent v2, mô-đun phản ứng ngành
[2026-10-07 22:47 -> 10-08 02:15] ──> Phase 6: Macro vòng 3, bỏ VietDataverse, backfill Vietcombank, ghép OHLCV, mô hình (b)/(c), --market vnindex
[2026-10-08 02:50 -> 02:54] ──> Phase 7: Macro vòng 4, chốt sơ đồ ngành, tách hiệu ứng lịch (c0/c1/c2), gói bàn giao macro-1.0.0
[2026-10-08 11:53 -> 18:45] ──> Phase 8: Chẩn đoán khối lượng, snapshot tăng dần, xuất db_export, dựng bộ slide
[2026-10-11 ...]            ──> Phase 9: Review độc lập dữ liệu đầu ra, script thuyết trình, cập nhật slide v2
```

---

## 3. CHI TIẾT CÁC GIAI ĐOẠN PHÁT TRIỂN (xem file riêng trong `phases/`)

| # | Giai đoạn | File chi tiết |
|---|---|---|
| 1 | OHLCV: thu thập và hợp nhất hai nguồn | `phases/01_Phase1_OHLCV_Thu_thap_va_Hop_nhat.md` |
| 2 | OHLCV: pipeline đặc trưng, nhãn, chia tập | `phases/02_Phase2_OHLCV_Pipeline_Dac_trung_Nhan.md` |
| 3 | OHLCV giai đoạn 2: định giá, sự kiện, bằng chứng | `phases/03_Phase3_OHLCV_Giai_doan2_Su_kien_Bang_chung.md` |
| 4 | Macro vòng 1: nguồn và quy tắc thời điểm | `phases/04_Phase4_Macro_Vong1_Nguon_va_PIT.md` |
| 5 | Macro vòng 2: SBV, MOIT, Brent, ngành | `phases/05_Phase5_Macro_Vong2_SBV_MOIT_Brent_Nganh.md` |
| 6 | Macro vòng 3: Vietcombank, ghép OHLCV, đo hiệu quả | `phases/06_Phase6_Macro_Vong3_VCB_Ghep_OHLCV_Do_hieu_qua.md` |
| 7 | Macro vòng 4: chốt và bàn giao | `phases/07_Phase7_Macro_Vong4_Chot_va_Ban_giao.md` |
| 8 | Đóng gói database và bộ slide | `phases/08_Phase8_Dong_goi_DB_va_Slide.md` |
| 9 | Review độc lập dữ liệu đầu ra | `phases/09_Phase9_Review_doc_lap_du_lieu_dau_ra.md` |

---

## 4. BẢNG SO SÁNH ĐẶC THÙ CÁC NGUỒN DỮ LIỆU VÀ CÁCH XỬ LÝ

### 4.1. Hai nguồn giá cổ phiếu

| Tiêu chí | Vietcap (nguồn chính) | SSI iBoard (đối chiếu) | Xử lý của pipeline |
|---|---|---|---|
| Endpoint | `iq.vietcap.com.vn/.../price-history` | `iboard-api.ssi.com.vn/statistics/company/ssmi/stock-info` | Gọi HTTP trực tiếp, cache JSON thô theo mã |
| Phân trang | 1.000 dòng/trang | 40 dòng/trang | Duyệt hết trang; SSI kiểm số dòng nhận đủ so với tổng |
| Dữ liệu có | Giá gốc, giá điều chỉnh, tham chiếu/trần/sàn, khối ngoại chi tiết, sổ lệnh, số cổ phiếu lưu hành | Giá gốc, tham chiếu/trần/sàn, khối ngoại, số lệnh | Giữ cột chỉ Vietcap có (`VC_ONLY`) |
| Khối lượng | Gồm lô lẻ (suy luận, xem Phase 8) | Thường nhỏ hơn Vietcap | Giữ Vietcap; lấy SSI khi SSI lớn hơn hơn 5% |
| Độ khớp (80.211 cặp chung) | | | close 99,69%, high 99,99%, low 99,98%, open 98,60%, ref 97,71%, volume 38,61% |

### 4.2. Các nguồn vĩ mô

| Chuỗi | Nguồn chính | Nguồn đối chiếu | Quy tắc thời điểm | Trạng thái |
|---|---|---|---|---|
| Tỷ giá trung tâm (fx) | Cổng SBV (API Liferay `content-structures/137473`) | Vietcombank (không đạt làm nguồn chính) | `d <= t` (SBV đăng khoảng 08:00); bản đăng sau 09:00 lùi sang ngày sau | **degraded** (phủ 75,65%) |
| USD (DXY) | Yahoo `DX-Y.NYB` | FRED `DTWEXBGS` (tương quan 0,7664) | `d < t` | ready |
| Brent | Yahoo `BZ=F` | FRED `DCOILBRENTEU` (tương quan 0,8289) | `d < t` | ready |
| S&P 500 | Yahoo `^GSPC` | FRED `SP500` (lệch lớn nhất 0,1189%) | `d < t` | ready |
| VN-Index | vnstock (VCI) | Trung bình đều 48 mã (tương quan 0,9540) | `d = t` | ready |
| Giá xăng | MOIT (thông báo gốc) | Không có (`single_source`) | `period < t` | **degraded** (phủ 80,76%) |
| Lãi suất điều hành | Cổng SBV (1 bản ghi: QĐ 1123/QĐ-NHNN) | Không | Lớp giải thích | Chỉ từ 19/06/2023 |

---

## 5. BẢNG ĐỘ PHỦ VÀ TRẠNG THÁI CÁC CHUỖI (kết quả đo thực tế)

| STT | Chuỗi | Quan sát (n) | Khoảng thời gian | Phủ phiên VN từ 02/01/2020 | Kết luận |
|:---:|---|---:|---|---:|---|
| 1 | usdvnd_sbv | 1.565 | 12/2018 → 05/10/2026 | 75,65% đúng ngày | Không đạt (ngưỡng 98%) |
| 2 | dxy | 1.971 | 12/2018 → 05/10/2026 | 100% | Đạt |
| 3 | brent | 1.972 | 12/2018 → 05/10/2026 | 100% | Đạt (9 ngày thay lợi suất) |
| 4 | spx | 1.969 | 12/2018 → 05/10/2026 | 100% | Đạt có ghi chú (1 ngày lệch 0,119%) |
| 5 | vnindex | 1.954 | 12/2018 → 05/10/2026 | 100% (1.684 phiên khớp OHLCV) | Đạt |
| 6 | e5ron92_retail | 159 kỳ | 01/2018 → 01/10/2026 | 80,76% | Không đạt (một nguồn) |
| 7 | do005s_retail | 206 kỳ | 11/2014 → 01/10/2026 | không dùng làm đặc trưng | Báo cáo |
| 8 | usdvnd_vcb_sell | 1.495 ngày có số | 03/02/2020 → 05/10/2026 | 88,78% | Không đạt (tương quan 0,188) |

**Độ phủ giá xăng theo năm:** 2020: 77,78%, 2021: 18,00%, 2022: 85,94%, 2023: 91,97%, 2024: 100%, 2025: 98,39%, 2026: 97,84%.

---

## 6. QUY TẮC THỜI ĐIỂM (POINT-IN-TIME): KIẾN TRÚC CHỐNG NHÌN TRƯỚC

**Giờ quyết định: 14:45 (giờ Việt Nam) của phiên t.**

1. Mỗi dòng dữ liệu có `avail_date` (ngày dương lịch Việt Nam đầu tiên được phép dùng). Phiên t dùng quan sát có `obs_date` lớn nhất trong các dòng `avail_date <= t` (`asof.py`).
2. Không forward-fill ngầm: mỗi giá trị đi kèm `age_days`; vượt ngưỡng (fx, usd, brent, spx: 10 ngày; xăng: 45 ngày; VN-Index: 0) thì thành NaN và `mask = 1`.
3. "k phiên trước" của tỷ giá SBV được tra đúng **phiên giao dịch Việt Nam thứ k trước d**; thiếu bản ghi ngày đó thì NaN (không đo nhầm khoảng 2-3 tuần).
4. Kiểm thử bắt buộc: cắt cụt 200 phiên ngẫu nhiên, nhiễu đối kháng (nhân quan sát có ngày sau t với số ngẫu nhiên trong [1e3; 1e6]), căn lịch (0 vi phạm, 0 tuổi âm). Kết quả: 0 sai lệch.
5. Hiệu ứng qua đêm có thật nhưng bị cấm dùng: Spearman giữa lợi suất S&P ngày Mỹ d và lợi suất VN-Index phiên VN kế tiếp = **0,2070** (CI95 bootstrap khối tháng 0,1574 → 0,2507, n = 1.697, từ 2020). Mục này chỉ để báo cáo (`acceptance_report.md` mục 7).

Ở phía OHLCV, tương đương: giá điều chỉnh `adj_close_pit` dựng xuôi từ `return` và neo ở phiên đầu (D1), kiểm thử cắt cụt tại 200 mẫu cho 0 sai lệch, chuẩn hóa chỉ fit trên tập train.

---

## 7. KẾT QUẢ ĐO GIÁ TRỊ THỰC CỦA VĨ MÔ (BỐN FOLD WALK-FORWARD)

Mô hình đo: HistGradientBoosting (chỉ là phép đo, không phải mô hình cuối). (b) = 21 đặc trưng OHLCV; (c0) = (b) + 12 vĩ mô sạch; (c1) = (b) + 16 vĩ mô gồm tỷ giá và xăng. Placebo: hoán vị ngày vĩ mô 50 lần mỗi fold. Nguồn: `macro/out_macro/round4_calendar_check.json`.

| Fold (test) | AUC (b) | AUC (c0) | ΔAUC c0 | CI95 của Δc0 | Phân vị placebo | AUC (c1) | ΔAUC c1 |
|---|---:|---:|---:|---|---|---:|---:|
| 2023 | 0,4934 | 0,4986 | +0,0052 | [-0,0366; +0,0372] | 44 (không vượt p95 +0,0302) | 0,5685 | **+0,0751** |
| 2024 | 0,4989 | 0,5539 | +0,0550 | [-0,0072; +0,1106] | 100 (vượt p95 +0,0339) | 0,4964 | -0,0025 |
| 2025 | 0,5215 | 0,5267 | +0,0053 | [-0,0725; +0,0991] | 78 (không vượt p95 +0,0196) | 0,5101 | -0,0114 |
| 2026 | 0,5405 | 0,5861 | +0,0456 | [-0,0430; +0,1050] | 100 (vượt p95 +0,0029) | 0,5810 | +0,0405 |

**Đọc kết quả:** mức tăng +0,0751 ở 2023 gần như hoàn toàn đến từ tỷ giá và xăng (bỏ đi còn +0,0052, ở phân vị 44 của placebo). Ở 2024 và 2026, 12 đặc trưng sạch có vượt p95 placebo nhưng khoảng tin cậy 95% của cả bốn fold đều chứa 0, và AUC 2026 trên 0,58 đã được điều tra: không rò rỉ nhưng không bền. Kết luận: **chưa chứng minh được**, chưa phải "vô ích".

**Mô hình cơ sở OHLCV (21 đặc trưng, walk-forward):** AUC 0,5070 / 0,5175 / 0,5115 / 0,5275 (trung bình 0,5159, đạt kỳ vọng 0,51-0,52); MCC lớn nhất +0,0405 (kỳ vọng dưới 0,03: **không đạt**).

**Rank IC (offset 0, 320 ngày cách nhau 5 phiên):** `obi5` +0,0552 (t 5,55), `szr5` +0,0543 (t 5,19), `dist_lo252` +0,0365, `hit_up5` +0,0302. IC của `obi5` dao động 0,0357-0,0592 khi dịch ngày bắt đầu.

**Bảng phản ứng ngành (8 nhóm ngành x 5 driver):** 89/1.888 ô p < 0,05 (4,7%) so với placebo 4,6% (p95 6,1%): không tách khỏi nhiễu. 51 thẻ xuất, **0 thẻ strong**.

---

## 8. BẢNG PHÂN TÍCH NGUYÊN NHÂN GỐC VÀ CẢI TIẾN KỸ THUẬT (18 ĐIỂM)

| STT | Vấn đề phát hiện (Issue) | Nguyên nhân gốc (Root Cause) | Giải pháp kỹ thuật triển khai | Hiệu quả sau cải tiến |
|:---:|---|---|---|---|
| 1 | **Khối lượng chỉ khớp 38,61%** giữa hai nguồn | Từ 2023 khối lượng hai nguồn lệch hệ thống (khớp 90,8% năm 2020, 97,5% năm 2021, 69,2% năm 2022, 0,03% năm 2023, 0% năm 2024-2025). Độ chênh trung vị 2.525 cp, 98,9% không chia hết cho 100, phù hợp với việc Vietcap gồm lô lẻ | Giữ khối lượng Vietcap; lấy SSI khi SSI lớn hơn hơn 5%; `diag_volume.py` thử 4 cách định nghĩa | Hiểu rõ nguyên nhân; chưa xác định nguồn nào đổi cách tính (xem mục 10) |
| 2 | **Trần/sàn hỏng ngày 12/04/2021** (48 mã, cả hai nguồn) | Trần thấp hơn cả giá tham chiếu và giá cao nhất trong ngày | Tính lại từ tham chiếu theo biên độ HOSE 7%/HNX 10%/UPCoM 15% và bước giá | 49 dòng tính lại (`flag_band_computed`); 0 `close` ngoài trần/sàn |
| 3 | **Giá tham chiếu chưa trừ cổ tức tiền** (7 dòng) | Tham chiếu của nguồn lệch so với trung điểm trần/sàn | Đặt ref = trung điểm trần/sàn khi trần/sàn hợp lệ | 7 dòng `flag_ref_fixed` |
| 4 | **Giá mở cửa lệch 1.122 ô** | Chỉ xảy ra năm 2020 (467) và 2021 (655) | Chọn nguồn hợp lệ (low ≤ open, close ≤ high); ưu tiên nguồn có close trùng ref phiên sau | `src_ohlcv`: both 78.834, vc 1.904, ssi 49 |
| 5 | **Phiên không giao dịch** (540 dòng, ITA 503) | Chuyển sàn, ngừng giao dịch; giá/volume trong CSV là điền bù | Dòng điền bù đặt NaN trong `ohlcv_clean`; mẫu huấn luyện loại cửa sổ chạm no_trade | 0 giá trị bịa đi vào đặc trưng |
| 6 | **Giá điều chỉnh của nhà cung cấp neo ở phiên cuối** | Mang yếu tố hậu nghiệm | `adj_close_pit` dựng xuôi từ return, neo 1 ở phiên đầu (D1); chỉ dùng tỷ lệ | Test cắt cụt tại t có ý nghĩa thật; 0 sai lệch |
| 7 | **Nhãn đi ngang bị nhiễu** (±1e-16 thay vì 0) | `adj_close` là tích lũy số thực | |fwd_ret_5d| < 1e-9 quy về 0 (D19) | `is_flat` 2,13% khớp tỷ lệ close gốc (2,15%); 322 mẫu lệch so với nhãn tự tính ở macro đều là mẫu đi ngang |
| 8 | **Sổ lệnh lỗi** (126 dòng, ngày 01/10/2026 hai nguồn lệch 47 dòng) | Số lệnh ≤ 0, order_vol < volume, hoặc hai nguồn lệch | `flag_order_bad` → NaN cả 4 cột sổ lệnh (D4), cờ riêng `order_bad_dates` | Tỷ lệ `flag_order_bad` 0,16%; mẫu hợp lệ vẫn 75.672 |
| 9 | **`r_mkt` là trung bình đều 48 mã, không phải VN-Index** | Đặc tả ban đầu chưa có chỉ số thị trường | Thêm `--market vnindex` ghi ra `out_vnindex/` (D25-D26), giữ bản mặc định | Tương quan r_mkt 0,9545; không chọn bản nào dựa trên IC |
| 10 | **Cổng SBV thiếu bản ghi** (~1 tuần cuối mỗi tháng, 25/12/2024 → 10/06/2025) | Cổng không lưu bản ghi (không phải lỗi phân trang; truy vấn theo tuần/dateCreated/tiêu đề đều 0 bản ghi) | Không nội suy, không vá bằng nguồn khác; trạng thái degraded | Phủ 75,65%; trung thực về giới hạn |
| 11 | **"k phiên trước" của fx đo sai khoảng** | Lấy "k bản ghi trước" khi cổng có lỗ hổng làm `fx_ret5` đo 2-3 tuần | Tra đúng phiên VN thứ k trước d, thiếu thì NaN | `fx_ret5` 75,65%, `fx_ret20` 74,29% (đúng ngữ nghĩa) |
| 12 | **SBV trả HTTP 403** (07/10/2026 14:35, yêu cầu thứ 5) | WAF chặn khi thăm dò thêm | Dừng ngay, ghi `_blocked.json`, cooldown 6 giờ; không chạy `--backfill` | Không lách; các vòng sau tôn trọng cooldown |
| 13 | **Brent: lợi suất nhiễu do đổi hợp đồng** | Yahoo `BZ=F` là hợp đồng tương lai liên tục | Thay lợi suất bằng FRED chỉ khi lệch > 0,05 **và** là ứng viên đổi hợp đồng (3 ngày làm việc cuối tháng, 2 ngày đầu tháng) | Ngày bị thay 27 (vòng 1) → 9 (vòng 2); 18 ngày giữ Yahoo gắn cờ `spot_futures_gap`; 21/04/2020 = 19,33 giữ nguyên |
| 14 | **Giá xăng không có API, URL gợi ý trả 404** | Trang tìm kiếm chỉ dựng sẵn trang 1; các trang sau tải bằng POST | Dùng `/?page=search` và endpoint `/?module=Content.Listing&cmd=redraw` của chính trang; UA tự khai báo, 1 yêu cầu/10 giây, ≤ 250 yêu cầu/lần | 891 trang đọc, 159 kỳ E5RON92, 206 kỳ DO; còn 63 kỳ thiếu |
| 15 | **Vietcombank thử thay SBV không đạt** | API rỗng 238 ngày 2019-2022; là tỷ giá giao dịch, khác định nghĩa tỷ giá trung tâm | Tiêu chí đặt trước khi xem kết quả; không đạt thì giữ SBV degraded | Phủ 88,78%; tương quan 0,188 (ngưỡng 0,8); không hạ ngưỡng |
| 16 | **Scaler lộ thống kê tương lai ở fold cũ** | `features_z` fit trên train đến 2024 | Mỗi fold dùng scaler fit trên train của chính fold (`scaler.json["folds"]`) | Tái tạo `features_z` từ scaler chính: 0 ô lệch |
| 17 | **AUC đổi tới ±0,06 chỉ vì đổi tập dòng** | Tập dòng đánh giá khác nhau (mọi dòng có nhãn vs 75.672 mẫu hợp lệ) | Ghi số trước/sau (DECISIONS #39); báo cáo thẳng độ mong manh | fold 2023: AUC (a) 0,4914 → 0,5529, ... mọi "tín hiệu" mức ngày là mong manh |
| 18 | **Mức tăng đẹp ở 2023 có thể là hiệu ứng lịch** | Mặt nạ/tuổi dữ liệu mã hóa lịch | Vòng 4: tách (c0), (c1), (c2) và placebo hoán vị NGÀY | Mức tăng 2023 do tỷ giá, xăng; 12 đặc trưng sạch +0,0052 |

---

## 9. TRẠNG THÁI KIỂM THỬ VÀ TÁI LẬP

| Hạng mục | Kết quả | Ghi chú |
|---|---|---|
| Test macro (`pytest macro/tests`) | 29/29 đạt | Chạy lại ngày 11/10/2026 |
| Test OHLCV (`pytest ohlcv/tests`) | 16/16 đạt | Theo báo cáo dự án; **chưa chạy lại** trong phiên review (~4 phút) |
| Tái lập hai lần, SHA-256 trùng | OHLCV 15 file; macro 30 file (vòng 3) | Vòng 4 kiểm riêng đầu ra mới |
| Cắt cụt 200 mẫu (OHLCV và macro) | 0 sai lệch | |
| Nhiễu đối kháng (macro) | 0 giá trị đổi | |
| Số yêu cầu tới `vietdataverse.online` | 0 | Đã bỏ nguồn này theo quyết định người dùng (vòng 3) |
| Kiểm định độc lập (Phase 9) | Nhãn 0/75.672 lệch; cửa sổ 300 mẫu sai số 2e-7; macro 11 đặc trưng sai số 4e-8 | Xem Phase 9 |
| `db_export` | 34/34 kiểm tra toàn vẹn; SHA-256 9 CSV khớp; SQLite `integrity_check` ok | PostgreSQL DDL **chưa chạy thử** trên server thật |

---

## 10. TỒN ĐỌNG, GIỚI HẠN ĐÃ BIẾT VÀ VIỆC CHƯA LÀM

**Giới hạn của dữ liệu (đã ghi trong tài liệu dự án):**
- Số liệu giá chưa đối chiếu với số liệu gốc của sàn HOSE/HNX, chỉ so Vietcap với SSI.
- Tỷ giá phủ 75,65%, giá xăng phủ 80,76% và là nguồn duy nhất: hai nhóm này `degraded`, không dùng.
- Chuỗi chỉ khoảng 6,7 năm nên mỗi ô ngành x driver có ít đợt cú sốc.
- Kiểm tra mặt nạ không đạt ở fold 2023 (AUC 0,539, do `fx_age_days`); cột này không vào mô hình.
- `acceptance_report` OHLCV: IC `obi5` lệch +0,0052 so với tham chiếu (ngưỡng ±0,005); MCC lớn nhất 0,0405 (kỳ vọng dưới 0,03).
- Số tham chiếu giá xăng: 139 kỳ trong khoảng 21/01/2022-17/09/2026 so với 117 kỳ của tài liệu bên thứ ba: **Không đạt**, không sửa số cho khớp.

**Phát hiện thêm của phiên review 11/10/2026 (chưa xử lý):**
1. `dist_hi252` và `dist_lo252` thiếu 7,5% và `mom_120_20` thiếu 2,65% trong mẫu hợp lệ (mẫu đầu 2020), không có cờ mặt nạ riêng. Mô hình cây xử lý được NaN; mạng nơ-ron cần tự xử lý.
2. `fown_chg20` có 1.058 dòng (1,3%) với |z| > 10 (thang đo MAD rất nhỏ, đã bị cắt ở p1/p99).
3. Tỷ lệ nhãn "tăng" lệch giữa các tập: train 52,8%, val 55,5%, test 46,6%.
4. `brent_clean` là chỉ số tích lũy lợi suất, không phải giá Brent (phiên cuối 81,24 so với Yahoo 100,32), chỉ dùng để tính lợi suất.
5. Chưa xác định nguồn nào đổi cách tính khối lượng từ 2023 (điểm gãy nhỏ có thể có ở `volratio`, `logval20`).
6. 48 mã là mã lớn đang giao dịch; chưa kiểm chứng thiên lệch chọn mẫu (survivorship).
7. Cấu hình tải giá (Vietcap, SSI) dùng User-Agent giống trình duyệt cùng Origin/Referer của chính trang; chính sách "không giả trình duyệt" chỉ áp cho các nguồn nhà nước/ngân hàng ở macro. Nên rà lại nếu cần thống nhất chính sách.

**Chưa làm:** đối chiếu giá với nguồn gốc của sàn; mở rộng nhóm vĩ mô giai đoạn B (VIX, UST10Y đã cài nhưng TẮT; `fx_prem`, `ib_on`, `cpi_yoy` chưa làm vì thiếu nguồn kiểm chứng); nguồn tỷ giá đầy đủ hơn; ngày công bố thực tế cho các khối khác.

---

## 11. TỔNG KẾT BÀN GIAO

- **Vũ trụ cổ phiếu:** 48 mã, 1.684 phiên, 80.832 dòng, 02/01/2020 → 05/10/2026; 75.672 mẫu có nhãn (train 55.274, val 5.123, test 14.335, 940 mẫu đệm).
- **OHLCV (`ohlcv/out/`):** `ohlcv_clean`, `features_raw`, `features_z`, `features_explain`, `windows_X.npy` [75.672, 60, 5], `samples_index`, `splits.json`, `scaler.json`, `valuation_inputs`, `annual_summary` (336 dòng), `evidence_cards.jsonl.gz` (75.672 thẻ, 2.862.150 dữ kiện), `manifest.json` (sha256), báo cáo nghiệm thu và DQ. Bản VN-Index: `ohlcv/out_vnindex/`.
- **Macro (`macro/handover_macro/`, `macro-1.0.0`, 17 file):** `macro_X.npy` [75.672, 16], `macro_impact_X.npy` [75.672, 12], `macro_names.json`, `macro_use_in_model.json`, `feature_status.json`, `macro_context_text.parquet` (1.684 câu), `macro_evidence_cards.jsonl` (51 thẻ), `sector_map.csv` (8 nhóm), `macro_sector_report.md`, cùng `DATA_DICTIONARY`, `PIT_CONVENTION`, `USAGE_RULES`, `KNOWN_LIMITS`, `REPRODUCE`, `SECURITY_SCAN`.
- **Database (`db_export/`):** 9 bảng (`ohlcv_daily` 80.832, `features_daily`, `features_explain`, `labels` 75.672, `dim_stock` 48, `annual_summary` 336, `macro_daily` 1.684, `macro_events` 367, `macro_series` 22.703), SQLite + CSV + DDL PostgreSQL.
- **Slide:** `slides/FinSTAR_DuLieu_v2.pptx` (30 slide; mục 03 "Giá và vĩ mô" là slide 15-21, có ghi chú diễn giả); bản gốc `FinSTAR_DuLieu.before_notes.pptx`.
- **Quy tắc làm việc xuyên suốt:** không nhìn trước; không bịa số; không lách chặn; không chỉnh ngưỡng theo kết quả; báo cáo theo từng fold; mọi mục nghiệm thu ghi Đạt / Không đạt / Chưa thể đánh giá.
