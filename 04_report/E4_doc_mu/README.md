# E4: đọc mù 40 lời giải thích (T-044)

- Nguồn: 5.296 lời giải thích val của head 2 `q15b_ck1872` (`runs/t1/h2/web_val_ck1872/gen_val.parquet`), chỉ val, không đụng test.
- Mẫu: 40 dòng, seed 0: 20 kịch bản UP + 20 DOWN, mỗi nhóm 10 mẫu bộ kiểm coi là ngược kịch bản và 10 mẫu không. Thứ tự đã xáo.
- Hai người đọc (A, B) đọc độc lập, không xem cột `nguoc_kich_ban` và không trao đổi. Mỗi mẫu trả lời 3 câu, ghi `1` (đúng) hoặc `0` (sai):
  1. `so_dung_ngu_canh`: mọi con số trong lời giải thích được dùng đúng nghĩa so với fact sheet (đúng đại lượng, đúng kỳ, đúng dấu).
  2. `ket_luan_khop_du_kien`: dòng Kết luận đi theo các dữ kiện đã nêu, không bịa lý do ngoài fact sheet.
  3. `co_cau_thua_nhan_khi_nguoc`: nếu dữ kiện nghiêng ngược kịch bản thì lời giải thích có nói rõ; nếu không ngược thì ghi `1`.
- Báo cáo: tỷ lệ đạt từng câu theo người đọc, độ đồng ý A–B (Cohen's kappa), và liệt kê mẫu hai người cùng chấm 0. Điền vào bảng CH3-f của chương kết quả.
- Không sửa lời giải thích hay fact sheet trong file này.
