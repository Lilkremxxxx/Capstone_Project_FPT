# T-009 — Kiểm tra 20 dòng BCTN/ESG trong fact sheet so với PDF gốc

Ngày làm: 26/10/2026. Chỉ đọc, không sửa dữ liệu. Mọi việc nặng chạy trên minipc (`/tmp/t009/`).

## 1. Kết quả ngắn

| Kết quả | Số dòng |
|---|---|
| KHỚP (mọi ý đều đúng) | **8/20** |
| KHỚP MỘT PHẦN (có ý sai) | **12/20** |
| SAI (mọi ý đều sai) | 0/20 |
| KHÔNG KIỂM ĐƯỢC | 0/20 |

- 5 dòng "Trích BCTN" (trích nguyên văn có số trang): **5/5 khớp**, đúng trang.
- 15 dòng tóm tắt "Báo cáo thường niên năm …": chỉ **3/15 khớp hết**. Tách thành 66 ý nhỏ thì **41 đúng, 25 sai (38% sai)**.
- **9/15 dòng tóm tắt sai từ một nửa số ý trở lên** (#9, 10, 11, 13, 14, 17, 18, 19, 20). Vì vậy "0 dòng SAI" không có nghĩa là dữ liệu ổn: theo quy tắc chấm ở mục 2, một dòng chỉ bị tính SAI khi mọi ý đều sai.

Mức đúng theo loại ý (dòng tóm tắt):

| Loại ý | Đúng / tổng |
|---|---|
| Có dùng GRI / SDGs / kiểm kê khí nhà kính / năng lượng tái tạo | 14/14 |
| Số cuộc họp HĐQT | 7/8 |
| Số lao động | 1/1 |
| Tỷ lệ lao động nữ | 5/7 |
| Số thành viên HĐQT | 7/14 |
| Tỷ lệ nữ trong HĐQT | 3/6 |
| Tỷ lệ thành viên HĐQT độc lập | **4/12** |
| Tỷ lệ tham dự họp HĐQT | **0/4** |

Tóm lại: các ý "có/không" (GRI, SDGs…) và số cuộc họp thì tin được. Các con số về **cơ cấu HĐQT** (số thành viên, tỷ lệ độc lập, tỷ lệ nữ, tỷ lệ tham dự) thì sai khoảng một nửa.

## 2. Cách làm

1. Lấy các dòng có chữ BCTN / "Báo cáo thường niên" (không tính tin tức) từ `ready_to_train_v4_4.parquet`. Có **201 dòng khác nhau** (không phải ~419): 152 dòng tóm tắt (116 dòng có số liệu + 36 dòng "chưa có thông tin công bố chi tiết"), 21 dòng "Trích BCTN", 17 dòng "Tỷ lệ HĐQT độc lập tăng/giảm X điểm", 6 dòng "mới công bố được N phiên", 5 dòng "lần đầu ghi nhận". Hai nhóm cuối không ghi mã/năm và lặp ở nhiều mã nên bỏ.
2. Chọn ngẫu nhiên (seed 0): 5 dòng "Trích" + 15 dòng tóm tắt, ưu tiên dòng có trong val/test, tối đa 2 dòng mỗi mã, tối đa 3 dòng mỗi năm (dòng tóm tắt). Kết quả: 14 dòng có trong val/test, 6 dòng chỉ có trong train.
3. Tìm PDF theo `pdf_sha256` trong `esg_report_registry_v32`. Trên minipc chỉ có 29/283 PDF (toàn bộ là năm 2025, ở `Script_auto_crawl/data/bctn`). PDF gốc năm 2020–2024 nằm trên máy của bạn trong nhóm (`C:\Users\MSI\Desktop\...`), không có trên minipc hay PC1. Vì vậy tôi tải lại đúng 19 báo cáo cần kiểm từ link trong `BCTNupdate/legacy/capstone_v1/data/manifests/download_manifest.csv` (vietstock) vào `/tmp/t009/pdf/`. Có 7 file là zip/rar, đã giải nén. **Cả 19 báo cáo đều trùng sha256 với registry**, nên đây đúng là PDF gốc.
4. Lấy chữ bằng `pdftotext`. ACB 2023 và MWG 2020 là bản scan (không có chữ), nên tôi xuất trang ra ảnh và tự đọc bằng mắt.
5. Mỗi ý được đối chiếu với trang PDF. Số trang dưới đây là **số thứ tự trang trong file PDF** (không phải số in ở chân trang).

Cách chấm: KHỚP = mọi ý đúng; KHỚP MỘT PHẦN = có ít nhất 1 ý sai và ít nhất 1 ý đúng; SAI = mọi ý đều sai.

## 3. Bảng 20 dòng

Ghi chú: ✓ = đúng, ✗ = sai. "Cuối năm" = danh sách HĐQT tại 31/12 trong báo cáo.

| # | Mã / năm BC | sample_id (split) | Dòng (rút gọn) | Kết quả | Bằng chứng (trang PDF, trích ngắn) |
|---|---|---|---|---|---|
| 1 | GAS 2023 | GAS_20250121 (val) | Trích BCTN 2023 (tr. 37): «Tuân thủ pháp luật về bảo vệ môi trường…» | **KHỚP** | tr.37 có đủ câu trích (chữ ở bản in là tr.72–73). |
| 2 | SHB 2023 | SHB_20250310 (val) | Trích BCTN 2023 (tr. 3): «Năm 2006: … đổi tên thành … (SHB) với vốn điều lệ 500 tỷ đồng» | **KHỚP** | tr.3 có đúng câu này. File là "Tóm tắt BCTN SHB 2023". |
| 3 | SBT 2023 | SBT_20250120 (val) | Trích BCTN 2023 (tr. 47): «… 25 trạm điện mặt trời …» | **KHỚP** | tr.47 có đúng câu (bản in tr.93). |
| 4 | HPG 2025 | HPG_20260522 (test) | Trích BCTN 2025 (tr. 68): «AGRICULTURE SECTOR 2025 marks the 10th anniversary…» | **KHỚP** | tr.68 có đúng câu. Lưu ý: registry trỏ tới **bản tiếng Anh** (`annual-report-2025-hpg.pdf`), nên fact sheet tiếng Việt lại trích câu tiếng Anh. |
| 5 | GMD 2023 | GMD_20250121 (val) | Trích BCTN 2023 (tr. 30): «Năm 2023, Gemadept đã thực hiện giải ngân các dự án đầu tư…» | **KHỚP** | tr.30 có đủ các chữ của câu trích (bản in tr.59). |
| 6 | HAG 2024 | HAG_20250815 (test) | HĐQT 5; độc lập 20,0%; nữ 20,0%; tham dự họp 34,2% | **MỘT PHẦN** | ✓ 5 người cuối năm (tr.18: ông Thắng "Miễn nhiệm 10/5/2024"). ✓ 1 độc lập "Ông Trần Văn Dai Thành viên độc lập" → 1/5. ✓ 1 nữ (bà Võ Thị Mỹ Hạnh) → 1/5. ✗ **34,2%**: tr.59 bảng họp "20/20 100%… Võ Trường Sơn 4/20 20%…", các người khác 100%. Không có số 34,2% trong PDF. |
| 7 | DXG 2024 | DXG_20251124 (test) | HĐQT 5; độc lập 20,0%; 15 cuộc họp; gắn SDGs | **KHỚP** | tr.12 "gồm 05 thành viên… 01 Thành viên độc lập"; tr.37 "HĐQT đã tổ chức 15 cuộc họp trong năm 2024"; tr.41 "DXG đã tích hợp 17 Mục tiêu Phát triển Bền vững (SDGs)". |
| 8 | BVH 2024 | BVH_20250819 (test) | HĐQT 10; độc lập 10,0%; nữ 20,0%; 6 họp; LĐ nữ 48,9%; GRI, SDGs, kiểm kê KNK | **MỘT PHẦN** | ✓ tr.184 "Danh sách thành viên HĐQT… tại thời điểm 31/12/2024" có 10 người. ✗ **độc lập 10%**: cùng bảng có 3 người "Thành viên độc lập" (Ngô Thị Thu Trang, Trịnh Hồng Quang, Dương Trí Thành, từ 26/12/2024) → 30%. ✓ nữ 2/10 (Trần Thị Diệu Hằng, Ngô Thị Thu Trang). ✓ tr.229 "HĐQT đã tổ chức 06 cuộc họp". ✓ tr.116 "Nữ 3.164 48,9%". ✓ tr.13 báo cáo theo "Bộ tiêu chuẩn… của GRI". ✓ tr.58 "Gắn kết mục tiêu toàn cầu về phát triển bền vững (SDGs)". ✓ tr.224 "đã công bố số liệu phát thải Phạm vi 1, 2". |
| 9 | HAG 2025 | HAG_20260619 (test) | HĐQT 5; độc lập 14,3%; nữ 42,9%; LĐ nữ 30,2% | **MỘT PHẦN** | ✓ tr.21 "Thành viên HĐQT nhiệm kỳ 2025 - 2030" có 5 người. ✗ **độc lập 14,3%** (=1/7): cuối năm chỉ bà Hà Kiết Trân độc lập → 1/5 = 20%. ✗ **nữ 42,9%** (=3/7): 3 nữ (Hạnh, Kim Chi, Kiết Trân) trên 5 người → 60%. ✓ tr.45 biểu đồ giới tính "Nữ 30.2% … Nam 69.8%" (chỉ tính khối gián tiếp). |
| 10 | ACB 2023 | ACB_20250304 (val) | HĐQT 7; độc lập 28,6%; nữ 28,6%; LĐ nữ 65,3%; GRI; kiểm kê KNK | **MỘT PHẦN** | (bản scan, đọc ảnh) ✗ **HĐQT 7**: tr.53 "Thành viên và cơ cấu của HĐQT nhiệm kỳ 2023 – 2028" có 9 người. ✗ **độc lập 28,6%**: chỉ "Trịnh Bảo Quốc – Thành viên độc lập" → 1/9 = 11,1%. ✗ **nữ 28,6%**: 2 nữ (Đinh Thị Hoa, Đặng Thu Thủy) → 2/9 = 22,2%. Các số 7 / 2/7 là của nhiệm kỳ cũ 2018–2023 (hết 12/4/2023). ✓ tr.95 "Tỷ lệ nhân viên nữ… 31 tháng 12 năm 2023 là 65,29%". ✓ tr.86 "tổng lượng phát thải GHG năm 2023… 30.708 tấn CO2". ✓ (yếu) tr.86 "Phạm vi 2) theo tiêu chuẩn của GRI" — chỉ dùng GRI để phân loại phát thải. |
| 11 | HSG 2025 | HSG_20260127 (test) | HĐQT 6; độc lập 83,3%; tham dự 63,3%; 1 cuộc họp; kiểm kê KNK; NL tái tạo | **MỘT PHẦN** | ✓ tr.32 "6 thành viên… số lượng thành viên HĐQT Độc lập là 02 thành viên". ✗ **83,3%**: 2/6 = 33,3%. ✗ **1 cuộc họp**: tr.34 "tổ chức 75 phiên họp". ✗ **63,3%**: bảng tr.34 cả 6 người "75 100%". ✓ tr.61 "định lượng phát thải… theo tiêu chuẩn ISO 14064-1:2018". ✓ tr.30 "lắp đặt điện mặt trời áp mái tại một số nhà máy". |
| 12 | GMD 2023 | GMD_20250117 (val) | HĐQT 10; độc lập 30,0%; nữ 20,0%; 8 họp; kiểm kê KNK | **KHỚP** | tr.20 "HĐQT… 2023 đến 2028 gồm 10 thành viên… 3 thành viên độc lập". tr.16 danh sách có 2 nữ (Bùi Thị Thu Hương, Nguyễn Minh Nguyệt). tr.23 "HĐQT đã tổ chức 8 cuộc họp". tr.46 "kết quả kiểm kê và báo cáo phát thải khí nhà kính năm 2022 và 2023" (ở công ty con Gemadept Dung Quất). |
| 13 | VCI 2025 | VCI_20260519 (test) | HĐQT 8; áp dụng GRI | **MỘT PHẦN** | ✗ **HĐQT 8**: tr.48–49 "THÀNH VIÊN HỘI ĐỒNG QUẢN TRỊ" chỉ có 6 người; bảng họp tr.50 cũng 6 người "29 100%". ✓ tr.62 "dựa trên Hướng dẫn… (Global Reporting Initiative - GRI)". |
| 14 | VCB 2023 | VCB_20250207 (val) | HĐQT 5; độc lập 20,0%; tham dự 93,2%; 59 họp; 23.493 LĐ; LĐ nữ 53,0%; GRI | **MỘT PHẦN** | ✗ **HĐQT 5**: tr.46 bảng "Cơ cấu HĐQT" có 9 người cuối năm (ông Trương Gia Bình hết nhiệm kỳ 21/4/2023). ✗ **20%**: chỉ ông Vũ Viết Ngoạn "TV độc lập" → 1/9 = 11,1%. ✗ **93,2%**: tr.46 cột "Tỷ lệ tham dự họp" là 100% cho 9 người, 0% cho ông Bình; không có 93,2%. ✓ tr.46 "tổ chức họp 59 phiên họp". ✓ tr.81 "Vietcombank có 23.493 nhân viên". ✗ **LĐ nữ 53%**: tr.66 "SỐ LÃNH ĐẠO LÀ NỮ… 53%… THEO GIỚI TÍNH 60% NỮ 40% NAM" → 53% là tỷ lệ lãnh đạo nữ, lao động nữ là 60%. ✓ tr.20 "Tiêu chuẩn toàn cầu về Báo cáo Phát triển bền vững (GRI)". |
| 15 | MWG 2020 | MWG_20210406 (train) | LĐ nữ 42,0% | **KHỚP** | (bản scan, đọc ảnh) tr.56 "HƠN 70.000 NHÂN SỰ… NAM 58%… NỮ 42%". |
| 16 | ACB 2021 | ACB_20220701 (train) | HĐQT 8; độc lập 25,0%; nữ 28,6%; LĐ nữ 66,0% | **MỘT PHẦN** | ✓ tr.38 "hiện nay có tám thành viên". ✓ tr.38 "Hội đồng quản trị ACB có hai thành viên độc lập" → 2/8. ✗ **nữ 28,6%** (=2/7): 2 nữ (Đinh Thị Hoa, Đặng Thu Thủy) trên 8 người → 25%. ✓ tr.16 "Nữ 7.992 66,0". |
| 17 | VCB 2021 | VCB_20220520 (train) | HĐQT 11; độc lập 18,2%; 60 họp; GRI | **MỘT PHẦN** | ✗ **HĐQT 11**: tr.48 bảng có 10 người trong năm, 2 người rời (Nghiêm Xuân Thành, Eiji Sasaki) → 8 người cuối năm. ✗ **18,2%** (=2/11): chỉ 1 người độc lập "Trương Gia Bình… Thành viên độc lập" (tr.48, tr.71) → 1/8. ✓ tr.48 "tổ chức họp 60 phiên họp". ✓ tr.64 "TIÊU CHUẨN KINH TẾ (GRI 200)". |
| 18 | VNM 2022 | VNM_20230330 (train) | HĐQT 11; độc lập 27,3%; tham dự 100,0%; 4 họp; NL tái tạo | **MỘT PHẦN** | ✗ **HĐQT 11**: tr.81 "Theo Điều lệ… có 11 thành viên. Hiện nay Vinamilk đã có 10 thành viên HĐQT và đang khuyết 01". ✗ **27,3%** (=3/11): tr.83 "Vinamilk có 03 thành viên độc lập" → 3/10 = 30%. ✗ **100%**: tr.80 "Ông Michael Chye Hin Fah… 3/4 75%". ✓ tr.80 "04 cuộc họp chính thức trong năm". ✓ tr.45 "năng lượng xanh như từ CNG, Biogas, năng lượng mặt trời… gần 87%". |
| 19 | SHB 2022 | SHB_20230829 (train) | HĐQT 7; độc lập 14,3%; 7 họp; LĐ nữ 50,0% | **MỘT PHẦN** | ✗ **HĐQT 7**: tr.40 "Hội đồng Quản trị SHB gồm có 06 thành viên; Trong đó có 01 thành viên HĐQT độc lập" (nhiệm kỳ 2022–2027). Số 7 là nhiệm kỳ cũ 2017–2022 (tr.43). ✗ **14,3%**: 1/6 = 16,7%. ✓ tr.46 "HĐQT đã tổ chức 7 cuộc họp trực tiếp". ✗ (lệch) **50,0%**: tr.79 chỉ ghi "Tỷ lệ lao động nữ… luôn cao trên 50%"; số 50% là nữ trong ban lãnh đạo cấp cao. |
| 20 | VIC 2022 | VIC_20230418 (train) | HĐQT 6; NL tái tạo | **MỘT PHẦN** | ✗ **HĐQT 6**: tr.34 "Hội đồng Quản trị (HĐQT) gồm chín thành viên… ba thành viên HĐQT độc lập". ✓ tr.80 "TTTM của Vincom Retail đã được lắp đặt pin năng lượng mặt trời". |

## 4. Các lỗi có hệ thống

1. **Lấy sai thời điểm khi đếm HĐQT.** Nhiều số lấy theo nhiệm kỳ cũ, theo điều lệ, hoặc theo "mọi người có mặt trong năm" chứ không theo danh sách cuối năm: ACB 2023 (7 người của nhiệm kỳ cũ thay vì 9), SHB 2022 (7 → 6), VNM 2022 (11 theo điều lệ → thực tế 10), HAG 2025 (chia cho 7 người có mặt trong năm, nhưng cuối năm chỉ 5), BVH 2024 (bỏ sót 3 thành viên độc lập mới vào 26/12/2024). Cần một quy tắc chung: lấy danh sách tại 31/12 (hoặc ngày cuối năm tài chính).
2. **Tử số và mẫu số không cùng một nhóm người.** Ví dụ ACB 2021: HĐQT 8 nhưng tỷ lệ nữ 2/7; HAG 2025: HĐQT 5 nhưng tỷ lệ 1/7, 3/7. Kiểm trên cả 283 báo cáo: **9/164** báo cáo có (tỷ lệ độc lập × số thành viên) không ra số nguyên, **2/45** với tỷ lệ nữ. Đây là cách kiểm rẻ để tìm lỗi.
3. **Tỷ lệ tham dự họp: 0/4 đúng.** Bằng chứng của pipeline là câu do máy tự viết, không có trong PDF, ví dụ HAG 2024 "Trang 60: Tổng tỷ lệ tham dự họp HĐQT đạt 34.17% (82/240)", VCB 2023 "93.18% (41/44)", VNM 2022 "100.0% (16/16)". Nên bỏ trường này hoặc tính lại từ bảng.
4. **Bằng chứng của pipeline hay trỏ vào trang mục lục hoặc là câu suy ra.** Ví dụ VCI 2025 "Trang 5: … gồm 8 thành viên" (tr.5 là mục lục), VIC 2022 "Trang 2: … gồm 6 thành viên" (tr.2 là mục lục), ACB 2023 "Suy diễn từ căn cứ tỷ lệ HĐQT: / 7 thành viên". Không thể tin trường `Evidence` trong `features_v2.md`.
5. **Tỷ lệ độc lập rất cao (≥ 80%) đáng ngờ:** 15 báo cáo (DPM 2025, GMD 2024, HSG 2023/2024/2025, LPB 2024, PDR 2020/2022, PVD 2021/2023, SAB 2021/2025, SBT 2023, STB 2025, TCB 2024). HSG 2025 đã kiểm và sai (83,3% so với thực tế 33,3%). Số cuộc họp HĐQT ≤ 2 ở HSG 2020/2021/2025 (thực tế 2025 là 75 phiên) → nên kiểm lại cả 3.
6. **Nhầm chỉ số.** VCB 2023 lấy "53% lãnh đạo là nữ" làm tỷ lệ lao động nữ (đúng là 60%); SHB 2022 đổi "trên 50%" thành "50,0%".
7. **"Áp dụng chuẩn GRI" hơi quá lời.** Chính pipeline ghi "Có trích dẫn/thuật ngữ GRI nhưng chưa có tuyên bố áp dụng" (GMD, HSG, VCI, VCB, SHB…), nhưng fact sheet vẫn viết "áp dụng chuẩn GRI". Trong mẫu kiểm, VCB, VCI, BVH có báo cáo theo GRI thật; ACB 2023 chỉ nhắc GRI khi phân loại phát thải.
8. **Ngày hiệu lực đúng logic, không lộ dữ liệu tương lai.** "hiệu lực từ phiên" trùng `effective_session` của registry ở cả 157 cặp (dòng, mã). Không có dòng nào xuất hiện trước ngày hiệu lực (0/3.679 dòng). Các ngày trễ (SBT tháng 10, HSG tháng 1) là do năm tài chính lệch (SBT kết thúc 30/6, HSG kết thúc 30/9), không phải lỗi. Lưu ý: "năm 2025" của HSG thật ra là niên độ 10/2024–9/2025.
9. **Dòng "Trích BCTN": đúng, nhưng có 3 điểm cần biết.** (a) "tr. N" là số trang trong file PDF, khác số in trên trang (GAS tr.37 = trang in 72–73), nên người đọc mở bản in sẽ không thấy. (b) HPG 2025 dùng bản tiếng Anh. (c) Câu trích có thể ghép các đoạn không liền nhau: ở GMD 2023 (tr.30), câu trong «…» ghép tiêu đề bảng với một câu ở đoạn khác. Mọi chữ đều có trên trang, nhưng câu trích không chép nguyên văn. Cần biết điều này khi chấm grounding cho head 2. (d) Nhiều câu trích ít giá trị cho dự báo (lịch sử đổi tên SHB năm 2006, câu giới thiệu mảng nông nghiệp HPG).
10. **Lưu trữ PDF.** PDF gốc 2020–2024 không có trên minipc/PC1, chỉ có trên máy MSI của bạn trong nhóm. Có thể tải lại từ manifest (19/19 trùng sha256), nhưng 7 file là zip/rar. Có thể chép các PDF này về minipc để lần sau kiểm cho dễ. Đây chỉ là gợi ý, tôi chưa làm.

## 5. Những gì chưa kiểm

- Chỉ kiểm 20 dòng. 17 dòng "tăng/giảm X điểm %" và các dòng "lần đầu ghi nhận" chưa kiểm (chúng dựa trên cùng các tỷ lệ HĐQT ở trên, nên khả năng cao là cũng sai theo).
- Với dòng có nhiều ý "có/không" (GRI…), tôi chỉ xác nhận là có một đoạn hỗ trợ, chưa đánh giá xem doanh nghiệp có "áp dụng đầy đủ" hay không.
- Hai bản scan (ACB 2023, MWG 2020) được đọc bằng mắt trên ảnh 90 dpi.
- File tạm: minipc `/tmp/t009/` (PDF, text, script). Script trên PC1: `C:\Users\NhatBang\AppData\Local\Temp\claude\D--Learning-FPT-Semester-9-AI-Capstone\9e3732b6-ccca-4c59-8e17-08c8f6c277bf\scratchpad\t009\`.
