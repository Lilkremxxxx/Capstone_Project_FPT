# GIAI ĐOẠN 0: TIỀN ĐỀ BCTC & HẠ TẦNG PHÂN TÁN 3 NODE (2020 - 2026)

**Mã giai đoạn:** `PHASE-00-BCTC-FOUNDATION`  
**Khung thời gian:** 25/09/2026 – 06/10/2026  
**Thư mục lưu trữ mã nguồn cũ:** `D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Process\`  
**Tệp dữ liệu đầu ra hợp nhất:** `BCTC_Done/` (48 folder mã cổ phiếu, `bctc_multimodal_dataset.parquet`, `bctc_multimodal_dataset.csv`)  
**Tài liệu tham chiếu:** `C:\Users\MSI\Desktop\BCTN\-BÁO-CÁO-LỊCH-SỬ-THỰC-NGHIỆM-VÀ-TI.txt`

---

## 1. MỤC TIÊU VÀ BỐI CẢNH CÔNG NGHỆ

Giai đoạn tiền đề tập trung giải quyết bài toán cốt lõi của dữ liệu tài chính Việt Nam:
1. **Thu thập và bóc tách Báo cáo Tài chính (BCTC):** Xử lý toàn bộ 48 mã cổ phiếu thuộc rổ VN30, nhóm Ngân hàng và Top Midcap trong giai đoạn 2020 – 2026 (tương ứng **1.226 kỳ BCTC quý**, hơn 60.000 trang scan).
2. **Khắc phục hạn chế OCR truyền thống:** Hơn 90% BCTC là bản scan/photocopy có dấu mộc đỏ, chữ ký tươi, bảng biểu nhiều tầng và các trang bảng khổ ngang xoay 90 độ khiến Tesseract và PaddleOCR thất bại hoàn toàn.
3. **Thẩm định Kế toán Tất định (Deterministic Accounting Validator):** Thiết lập 5 tầng trạm kiểm soát (Checkpoints) độc lập để thẩm định tính cân đối kế toán tuyệt đối ($Assets = Liabilities + Equity$, $Net Income = EBT - Tax$, v.v.).

---

## 2. TIẾN TRÌNH 10 GIAI ĐOẠN PHÁT TRIỂN TIỀN ĐỀ

```text
[2026-09-25 22:38] ──> BCTC Phase 1: Crawler truyền thống & SQLite/Postgres (crawler_Data/)
[2026-09-25 23:18] ──> BCTC Phase 2: Thử nghiệm ban đầu với VLM OCR (test_qwen_vl_pdf.py)
[2026-09-26 00:02] ──> BCTC Phase 3: Thực nghiệm so sánh Qwen2.5-VL vs Gemma-3-Vision
[2026-09-26 14:55] ──> BCTC Phase 4: Các vòng lặp kiểm toán kế toán độc lập (Iter 0 -> Iter 2)
[2026-09-27 10:33] ──> BCTC Phase 5: Trích xuất ảnh bằng chứng đối soát lỗi in ấn 49.95B HPG
[2026-09-28 -> 30] ──> BCTC Phase 6: Thiết kế Cụm phân tán 3 Node, tối ưu Ollama Daemon 11435
[2026-09-30 -> 10-03] ──> BCTC Phase 7: Hoàn thành 22 mã cổ phiếu trên PC_Bang & 4 mã Lap_Nam (676 kỳ BCTC)
[2026-10-03 13:45] ──> BCTC Phase 8: Nghiệm thu 110 lượt kiểm toán 5 Checkpoints & Bàn giao Git
[2026-10-05 -> 06] ──> BCTC Phase 9: Hợp nhất toàn vũ trụ 48 mã cổ phiếu (Tích hợp PC_Tuan 22 mã)
[2026-10-06 21:00] ──> BCTC Phase 10: Data Sanity Audit, PostgreSQL Sync & Multi-Agent Evaluation
```

---

## 3. CHI TIẾT CÁC THỰC NGHIỆM VÀ ĐỘT PHÁ CÔNG NGHỆ

### 3.1 So sánh Mô hình: Qwen2.5-VL:7B vs Gemma-3-Vision
- **Qwen2.5-VL:7B:** Thời gian xử lý 14.2s/trang, độ chính xác tiếng Việt 98.5%, bảo toàn 100% số âm kế toán trong ngoặc đơn `( )`, tiêu thụ ~5.9 GB VRAM.
- **Gemma-3-Vision:** Thời gian xử lý 22.8s/trang, độ chính xác tiếng Việt 91.2%, làm mất 14% số âm ngoặc đơn, tiêu thụ ~7.2 GB VRAM.
- **Kết luận:** Lựa chọn Qwen2.5-VL:7B làm kiến trúc chuẩn cho toàn bộ pipeline.

### 3.2 Phát hiện Lỗi In ấn Vật lý 49,95 Tỷ Đồng trên BCTC Hòa Phát (HPG Q4/2024)
- **Vấn đề:** Bảng CĐKT BCTC scan gốc HPG Q4/2024 có Tổng Tài sản (Mã 270) in là **194.270 tỷ VNĐ**, trong khi Tổng Nguồn vốn (Mã 440) in là **194.320 tỷ VNĐ** (lệch đúng 49,95 tỷ VNĐ do lỗi in vật lý của đơn vị phát hành).
- **Giải pháp:** Pipeline trích xuất bằng chứng ảnh chụp gốc (`scratch/q4_p3.png`, `scratch/q4_p4.png`), gắn nhãn `SOURCE_DOCUMENT_INCONSISTENCY` thay vì cưỡng ép gán lỗi OCR, bảo toàn tính khách quan tuyệt đối của dữ liệu.

### 3.3 Thiết kế Cụm Phân tán 3 Node & Daemon Chuyên dụng
- **Master Node (`PC_Bang`):** GPU NVIDIA RTX 5060 Ti 16GB VRAM, xử lý 22 mã cổ phiếu trọng điểm (572 kỳ BCTC).
- **Worker 1 (`PC_Tuan`):** Xử lý 22 mã cổ phiếu bổ sung (CII, DCM, DGC, DPM, DXG, GMD, HAG, HAH, HSG, ITA, KBC, KDH, NKG, NVL, PDR, PLX, PNJ, POW, PVD, SAB, SBT, VND).
- **Worker 2 (`Lap_Nam`):** Phụ trách 4 mã quy mô vừa (ACB, FRT, PNJ, VJC).
- **Tối ưu hóa Ollama Daemon:** Chạy trên cổng riêng `11435`, cấu hình `OLLAMA_NUM_PARALLEL=2`, `OLLAMA_FLASH_ATTENTION=1`, VRAM duy trì 8.3 - 8.4 GB (51.5% công suất GPU).

### 3.4 Khắc chế Lỗi Nghẽn Tỷ Lệ (Unit Scale Mismatch) ở Ngành Ngân Hàng
- Do quy mô tài sản ngân hàng lên đến hàng triệu tỷ VNĐ, các bộ chia tỷ lệ cũ ép chia cho $10^6$ làm nợ phải trả tính toán bị âm hàng chục nghìn tỷ.
- Pipeline thiết lập phân hệ kế toán kép: Tự động phân tách Thông tư 49/2014/TT-NHNN (Ngân hàng) và Thông tư 200/2014/TT-BTC (Doanh nghiệp sản xuất), khôi phục scale chính xác cho 100% bản ghi.

---

## 4. KẾT QUẢ BÀN GIAO VÀ LIÊN KẾT SANG DỰ ÁN BCTN

1. **Tổng hợp dữ liệu BCTC hoàn chỉnh:** Đã hoàn tất và hợp nhất 1.226 kỳ BCTC của 48 mã cổ phiếu vào thư mục `BCTC_Done/` và đồng bộ vào bảng `financial_reports_quarterly` của cơ sở dữ liệu `fin_cap`.
2. **Nhu cầu cấp thiết về dữ liệu trực giao (Orthogonal Features):** BCTC chỉ cung cấp số liệu tài chính lịch sử, thiếu vắng các biến số quan trọng về:
   - Chiến lược và quản trị rủi ro của Ban Điều hành.
   - Cơ cấu quản trị công ty (Quy mô HĐQT, thành viên độc lập, tính đa dạng giới).
   - Cam kết phát triển bền vững và chỉ số phát thải ESG (Scope 1/2, tiêu chuẩn GRI, mục tiêu SDGs).
3. **Chuyển giao sang Pipeline BCTN:** Toàn bộ danh mục 48 mã cổ phiếu chuẩn mực (`Universe.json`) được chuyển giao làm đầu vào cho Pipeline Báo cáo Thường niên FinSTAR (C:\Users\MSI\Desktop\BCTN).
