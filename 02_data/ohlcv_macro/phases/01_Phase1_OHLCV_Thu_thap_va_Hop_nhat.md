# Phase 1: OHLCV, thu thập hai nguồn và hợp nhất từng ô

**Thời gian (mốc file):** 06/10/2026, từ 05:11 (`symbols.csv`) đến 18:41 (file CSV cuối). Code `datafetch/` hoàn tất lúc 18:28-18:41.
**Thư mục:** `ohlcv/datafetch/`, `ohlcv/data/`
**Mã nguồn:** `common.py`, `vietcap.py`, `ssi.py`, `reconcile.py`, `run.py`

## 1. Mục tiêu
Tạo một bảng giá ngày duy nhất cho 48 mã từ 02/01/2020, trong đó mỗi ô đều có nguồn gốc rõ ràng và mọi lần sửa đều có lý do.

## 2. Thực nghiệm
- **Thu thập:** gọi trực tiếp API công khai của Vietcap (1.000 dòng/trang) và SSI iBoard (40 dòng/trang); 3 luồng, tối đa 6 lần thử lại với lùi theo cấp số nhân; mỗi mã tải một lần rồi cache thành CSV thô (`data/raw/vietcap/`, `data/raw/ssi/`, 48 file mỗi nguồn).
- **Vì sao gọi HTTP trực tiếp:** README ghi vnstock đã rời PyPI; vnstock chỉ còn dùng để lấy danh sách mã và sàn.
- **Hợp nhất (`reconcile.py`):**
  1. Gộp theo (mã, ngày): Vietcap 80.740 dòng, SSI 80.258 dòng, chung 80.211, chỉ Vietcap 529, chỉ SSI 47.
  2. OHLC: khớp thì giữ; lệch thì chọn nguồn hợp lệ; cả hai hợp lệ thì ưu tiên nguồn có close bằng ref của phiên sau, rồi nguồn có volume lớn hơn rõ rệt.
  3. Tham chiếu/trần/sàn: chọn nguồn có trần/sàn bao được high/low và ref bằng trung điểm; hỏng cả hai thì tính lại từ ref theo biên độ và bước giá.
  4. Khối ngoại: so phần khớp lệnh hoặc tổng; Vietcap bằng 0 mà SSI lớn hơn 0 thì lấy SSI.
  5. Lưới phiên đầy đủ: mỗi mã một dòng cho mọi phiên của thị trường; phiên không giao dịch gắn `flag_no_trade`.
  6. Lợi suất: HOSE/HNX dùng `close/ref − 1`; UPCoM và ngày chuyển sàn dùng lợi suất điều chỉnh của nhà cung cấp.

## 3. Số liệu thu được
| Tiêu chí | Kết quả |
|---|---|
| Khớp hai nguồn (80.211 cặp) | close 99,69%, high 99,99%, low 99,98%, open 98,60%, ref 97,71%, ceiling/floor 99,91%, volume 38,61%, matched_value 30,10% |
| Kết quả cuối | 80.832 dòng, 48 mã, 02/01/2020 → 05/10/2026 |
| Ô trống trong 20 cột chính | 0 (trừ `return` phiên đầu) |
| Vi phạm OHLC / close ngoài trần-sàn | 0 / 0 |
| `src_ohlcv` | both 78.834; vc 1.904; ssi 49; none 45 |
| Cờ | `flag_no_trade` 540; `flag_row_inserted` 45; `flag_ref_fixed` 7; `flag_band_computed` 49; `flag_foreign_disagree` 341; `foreign_zero_confirmed` 2.879 |

## 4. Rào cản và quyết định
- **Khối lượng chỉ khớp 38,6%:** xem Phase 8 (chẩn đoán). Quyết định giữ Vietcap, lấy SSI khi lớn hơn hơn 5%.
- **12/04/2021:** trần/sàn của 48 mã hỏng ở cả hai nguồn, tính lại từ ref.
- **7 giá tham chiếu chưa trừ cổ tức tiền:** sửa bằng trung điểm trần/sàn (ví dụ DCM 2022-07-05: 32.000 → 30.200).
- **Phiên không giao dịch:** ACB 5 phiên, DGC 6, ITA 8 phiên chèn (+ 503 dòng no_trade theo ITA), LPB 10, SHB 3, VIB 7, VND 6.
- Mọi ô sửa đều ghi vào `data/reconcile_report.txt` kèm lý do.

## 5. Bằng chứng
`ohlcv/data/reconcile_report.txt`, `ohlcv/data/ohlcv_vn_2020_now_final.csv`, `ohlcv/data/interim/ohlcv_vietcap.csv`.
