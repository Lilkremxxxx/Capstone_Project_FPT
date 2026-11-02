# Đóng gói finstar_train_ready_v4

Sinh bởi `scripts/finstar/07_package_v4.py` từ v1 + `03_groundtruth_explanations.parquet` (v1–v3 giữ nguyên 100%). 79,676 quan sát, cùng split/label/OHLCV/macro với v1–v3.

## 1. Mục tiêu và cải tiến của v4
1. **Triệt tiêu 100% rò rỉ tương lai trong Ground Truth:**
   - Loại bỏ dòng 61 `excess_return_5d` / `forward_return_5d`.
   - Bổ sung bằng chứng động lượng phiên giao dịch (khối lượng, biên độ giá trong phiên, giá mở cửa) từ tín hiệu OHLCV lịch sử.
2. **Khớp số liệu BCTC giữa Prompt Prefix và Giải trình:**
   - Lấy đồng bộ từ Fact Sheet Vietcap API (`05d_bctc_api_facts.parquet`).
   - Loại bỏ hoàn toàn số 0 ảo (`Doanh thu đạt 0.0 tỷ`, `LNST đạt 0.0 tỷ`, `ROE: 0.00%`).
   - Mã bảo hiểm BVH tự động loại bỏ mệnh đề doanh thu.
   - Thể hiện chính xác số âm (lỗ kinh doanh).
3. **Ngân sách Token kiểm soát nghiêm ngặt:**
   - Ngưỡng MD&A prompt: 120 tokens Qwen2.5.
   - p99 kết hợp `(prompt + giải thích)` trên tập train: 985.0 tokens (chuẩn $\le 1024$).
   - p99 riêng prompt trên tập train: 369.0 tokens.

## 2. Kiểm toán Truncation & Zero Lookahead Bias
- Vi phạm Point-in-Time (`available_at > prediction_at`): 0.
- Vi phạm kiểm toán cắt cụt (Truncation Leakage Audit) tại 2022/2023/2024: 0.
- 4 kỳ KDH UNVERIFIED: 0 dòng trong v4 dùng làm PIT input hoặc xuất hiện trong prompt tag.

## 3. Mã băm SHA-256
- `v1`: `18782416b7a8f5dbf28331e4b0405aecccacb48214061fe196d5b1b8385c7e66` (bảo toàn nguyên vẹn)
- `v2`: `dffdf071aeb9c02346fd5b2abe9e810fbd22fa2b9f0a10d3d53c36bef39d40c2` (bảo toàn nguyên vẹn)
- `v3`: `b1e9b7974b341f831cf95f4b6abe7a7174b82b9d1da24f628ff918776cc1a9cf` (bảo toàn nguyên vẹn)
- `v4`: `d4a062892d071c9790eb696c4fbc594d8b8bff036c40a4ab4c44461289e6959d`
