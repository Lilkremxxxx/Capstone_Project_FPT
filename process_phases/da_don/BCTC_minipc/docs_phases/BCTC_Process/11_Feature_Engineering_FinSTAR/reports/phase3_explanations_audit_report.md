# BÁO CÁO NGHIỆM THU PHASE 3: TỔNG HỢP GROUND TRUTH GIẢI TRÌNH CÓ BẰNG CHỨNG (XAI v4)
**Thời gian hoàn thành:** 2026-10-15 21:38:46  
**Tập dữ liệu:** `D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Done\finstar\03_groundtruth_explanations.parquet`  

---

## 1. TỔNG QUAN TẬP GIẢI TRÌNH MỤC TIÊU
- **Tổng số bài giải trình Ground Truth:** 79,676 mẫu
- **Khung lý giải chuẩn mực:** 4 trụ cột phân tích tài chính CFA:
  1. Động lượng Kỹ thuật & Dòng tiền (`[SRC: OHLCV]`) — loại bỏ 100% dòng lợi suất 5 phiên tới.
  2. Nền tảng Kinh doanh & BCTC Quý (`[SRC: BCTC]`) — nguồn chuẩn Vietcap API fact sheet, đồng bộ prompt prefix.
  3. Sự kiện Xúc tác & Tin tức 7 ngày (`[SRC: News]`)
  4. Quản trị Doanh nghiệp & ESG (`[SRC: BCTN]`)
  5. Kết luận cơ chế nhân quả theo phân lớp dự báo.

---

## 2. KIỂM ĐỊNH TẤT ĐỊNH & KHÔNG ẢO GIÁC (ZERO-CORRUPTION & ZERO-LEAKAGE)
- [x] **Kiểm tra giá trên mẫu:** 100.00% chuỗi giá khớp ở 1,000 mẫu kiểm tra.
- [x] **Kiểm tra rò rỉ tương lai (Future Leakage):** 0 vi phạm (khớp tuyệt đối 0% rò rỉ excess_return_5d/forward_return_5d).
- [x] **Kiểm tra số 0 ảo (Zero Hallucination):** 0 vi phạm (0 câu 'đạt 0.0 tỷ', loại bỏ doanh thu bảo hiểm BVH = 0).
- [x] **Độ phủ trích dẫn nguồn gốc:** 100% các khối phân tích đều gắn thẻ provenance `[SRC: ...]`.
- [x] **Khóa thời gian BCTC:** 100% quan sát đồng bộ với PIT filing ID từ `05_bctc_features_obs.parquet`.
