# GIAI ĐOẠN 1: HỆ THỐNG CRAWLER ĐA TẦNG & THIẾT KẾ PHÂN LẬP DUAL-AGENT

**Mã giai đoạn:** `PHASE-01-BCTN-CRAWLER-DUAL-AGENT`  
**Khung thời gian:** Ngày 07 tháng 10 năm 2026  
**Thư mục làm việc:** `C:\Users\MSI\Desktop\BCTN\`  
**Mã nguồn chủ đạo:** `src/crawler.py`, `src/source_validator.py`, `src/subagent_extractor.py`, `src/subagent_evaluator.py`, `src/text_normalizer.py`, `bootstrap.ps1`, `Universe.json`  
**Cấu hình hệ thống:** `config/pipeline.yaml`, `config/domain_lexicon.txt`, `config/company_aliases.json`  

---

## 1. MỤC TIÊU VÀ BỐI CẢNH DỰ ÁN

Khi mở rộng bài toán từ Báo cáo Tài chính sang Báo cáo Thường niên (BCTN), cấu trúc dữ liệu thay đổi căn bản:
- BCTN là tài liệu dài hàng trăm trang, chứa nhiều thành phần văn bản định tính về quản trị và chiến lược.
- Nhiều doanh nghiệp phát hành các tài liệu thông báo triệu tập Đại hội đồng Cổ đông (ĐHĐCĐ), Báo cáo tình hình quản trị, hoặc Nghị quyết nhưng đặt tên file gây nhầm lẫn là BCTN.
- Mục tiêu giai đoạn 1:
  1. Xây dựng bộ thu thập đa tầng (Multi-tier Crawler) tải file PDF gốc vào cấu trúc `data/<TICKER>/<YEAR>/raw.pdf`.
  2. Thiết kế bộ lọc tính hợp lệ khắt khe (`SourceValidator`) loại bỏ các file rác/file giả mạo BCTN.
  3. Thiết lập kiến trúc phân lập 2 Agent độc lập (Sub-Agent 1: Trích xuất & Tự sửa chữa; Sub-Agent 2: Thẩm định chất lượng ngôn ngữ & số liệu).

---

## 2. KIẾN TRÚC HỆ THỐNG DUAL-AGENT

```text
               +-------------------------------------------+
               | Universe.json (48 Tickers, 2020-2026)     |
               +-------------------------------------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
| SUB-AGENT 1: Discovery, Extraction & Auto-Repair                        |
|                                                                         |
|  1. Multi-Tier Crawler: IR Official -> Regulators -> Portals            |
|  2. PDF Validation: Header %PDF, SHA256, Size, Min Pages                |
|  3. PyMuPDF Page Rendering (250 / 300 DPI) & Vector Reference Layer     |
|  4. Qwen2.5-VL-7B Inference Engine (AWQ / 4-bit, SDPA Attention)        |
|  5. Qwen Retry Hierarchy: NORMAL -> HIGH_RES -> TILE -> TARGETED        |
|  6. Unicode NFC & Layout Normalization (Preserve all financial numbers) |
+-------------------------------------------------------------------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
| SUB-AGENT 2: Independent Quality Evaluator                              |
|                                                                         |
|  1. Vietnamese Lexicon & Syllable Phonotactics Validity (>= 95%)        |
|  2. Overly Long Glued Token Detection (<= 1%)                           |
|  3. Mojibake Pattern Detection (<= 0.5%)                                |
|  4. Numeric Fidelity Cross-Check vs PyMuPDF Vector Text                 |
|  5. Instant Page Checkpoint (page_XXX.md, page_XXX.json)                |
|  6. Quality Gate Verdict: PASSED, RETRY_REQUIRED, or MANUAL_REVIEW      |
+-------------------------------------------------------------------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
| Output Delivery & Resumption (data/{TICKER}/{YEAR}/)                    |
|  - content.md, source_meta.json, eval_report.json, processing_meta.json |
+-------------------------------------------------------------------------+
```

---

## 3. NGUYÊN TẮC KIỂM DUYỆT TÍNH HỢP LỆ (`SourceValidator`)

Module `src/source_validator.py` vận hành theo 5 chốt chặn kỹ thuật:
1. **Magic Header & Checksum:** Xác minh định dạng bắt đầu bằng `%PDF`, kích thước file $\ge 100\text{ KB}$, tính toàn vẹn SHA-256 qua `src/pdf_utils.py`.
2. **Số trang tối thiểu (Minimum Page Count):** BCTN phải có tối thiểu 10 trang (`page_count >= 10`). Các văn bản 2–3 trang bị loại bỏ ngay.
3. **Mẫu từ chối nghiêm ngặt (Rejection Patterns):** Quét 15 trang đầu tiên để chặn các tài liệu không phải BCTN:
   - Báo cáo tình hình quản trị công ty (`báo cáo tình hình quản trị`).
   - Nghị quyết / Tài liệu họp ĐHĐCĐ (`nghị quyết đại hội đồng cổ đông`, `tài liệu họp đhđcđ`).
   - Bản cáo bạch chào bán chứng khoán (`bản cáo bạch`).
   - BCTC quý/bán niên riêng lẻ (`báo cáo tài chính quý`).
4. **Từ khóa định danh BCTN (Positive Keywords):** Yêu cầu xuất hiện cụm từ: `"báo cáo thường niên"`, `"annual report"`, hoặc `"bctn"` trên bìa hoặc trang mở đầu.
5. **Khớp năm báo cáo:** Xác minh năm tài chính được báo cáo ($T$) thay vì năm xuất bản ($T+1$).

---

## 4. TIÊU CHUẨN THẨM ĐỊNH CỦA SUB-AGENT 2 (QUALITY GATE)

Sub-Agent 2 đóng vai trò giám định độc lập, chỉ phê duyệt trạng thái `PASSED` cho trang khi thỏa mãn đồng thời:
- **Tỷ lệ từ vựng tiếng Việt hợp lệ:** $\ge 95\%$ dựa trên bộ từ điển `config/domain_lexicon.txt` (hơn 5.000 thuật ngữ tài chính, quản trị và chứng khoán Việt Nam).
- **Tỷ lệ từ bị dính chuỗi (Glued Tokens):** $\le 1\%$ (từ có độ dài $> 25$ ký tự không có dấu cách).
- **Tỷ lệ ký tự lỗi mã hóa (Mojibake):** $\le 0.5\%$ (phát hiện các chuỗi rác như `Ã¡`, `á»`, ``).
- **Bảo toàn số học (Numeric Fidelity):** So khớp toàn bộ con số tài chính với văn bản vector trích xuất từ PyMuPDF.

---

## 5. KẾT QUẢ GIAI ĐOẠN 1

- Thiết lập thành công môi trường chạy thực nghiệm qua script `bootstrap.ps1` trên GPU NVIDIA GeForce RTX 5060 Ti 16GB VRAM, CUDA 12.8, PyTorch 2.11.
- Định hình cấu trúc Universe chuẩn gồm **48 mã cổ phiếu** và **336 slots báo cáo** (2020 – 2026).
- Nhận diện sớm 5 trường hợp ngoại lệ lịch sử: `DCM-2020` (Missing), `ITA-2025` (Missing), `SBT-2025` (Missing), `GAS-2024` (Invalid do scan hỏng), và `ITA-2020` (Invalid do thông báo ĐHĐCĐ 2 trang).
- Đặt nền móng cho việc tối ưu hóa hiệu năng xử lý văn bản quy mô lớn ở Giai đoạn 2.
