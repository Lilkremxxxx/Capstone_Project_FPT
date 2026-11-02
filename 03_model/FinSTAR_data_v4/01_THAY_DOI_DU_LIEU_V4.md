# Dữ liệu train FinSTAR v4: nhãn head 1 mới trên nền v3

> 21/10/2026. Gói v4 = gói `FinSTAR_data_v3_2026-10-21` của nhóm (tin tức làm sạch, GT v8) + **nhãn head 1 làm lại**.
> Token features, đầu vào số, split, `sample_id` giữ nguyên. Lý do và số đo: `process_phases/14_de_xuat_nhan_v4.md`.

## 1. Vì sao làm lại nhãn

Nhãn v2/v3 (vnstock, ±1 điểm % cố định) có 4 lỗi đo:

| Lỗi | Bằng chứng |
|---|---|
| FLAT gần như chỉ đo "mã ít dao động" | FLAT train theo 5 nhóm vol20 (thấp → cao): 35,6 → 17,9%; theo năm 20–35%; theo mã 16–41% |
| Đếm 5 **dòng**, không phải 5 phiên | 35 mẫu có phiên ngừng giao dịch trong cửa sổ (VND, ACB, DGC, LPB, SHB, VIB khi chuyển sàn) |
| Giá vnstock, không phải giá đúng thời điểm | Ngày 2026-09-16 (cuối test): lệch trung vị 0,71 điểm % so với `adj_close_pit` |
| Hằng số co giãn hồi quy `EXCESS_SCALE = 4,59` | Tính trên toàn bộ dữ liệu, kể cả test |

## 2. Nhãn v4

- **Giá:** `adj_close_pit` của export `Data_OHLC` (minipc), sha `d82a1fc4…`.
- **5 phiên theo lịch sàn.** Mẫu có phiên ngừng giao dịch ở t..t+5, hoặc chưa đủ 20 phiên lịch sử để đo độ dao động, có `head1_mask = 0`.
- **Mốc:** trung vị `forward_return_5d` cùng ngày của các mẫu hợp lệ. Không dùng VN-Index.
- **FLAT:** |excess| < k × σ_riêng × √5.
  - σ_riêng (`sigma_idio60`) = độ lệch chuẩn 60 phiên của (lợi suất ngày − trung vị cùng ngày), chỉ dùng dữ liệu đến hết t.
  - k = **0,2707**, fit trên train để tỷ lệ FLAT train giữ như cũ (26,5%).
  - k fit trên cả train 2020–2024, nên định nghĩa nhãn của fold 2023/2024 có nhìn trước nhẹ (giống scaler token). Không ảnh hưởng val/test.
- **Mã hoá và đơn vị không đổi:** `label_direction` −1 FLAT / 0 DOWN / 1 UP; lợi nhuận tính bằng điểm %.

Kết quả:
- FLAT train theo 5 nhóm vol20: 26,5 / 26,7 / 27,4 / 26,8 / 25,3%.
- 7,2% nhãn đổi so với v3.
- Tỷ lệ DOWN / FLAT / UP: train 36,1 / 26,5 / 37,3%; val 36,0 / 26,1 / 37,9%.

## 3. Cột trong `finstar_train_table_v4.parquet` (127 cột = 120 của v3 + 7)

| Cột | Ý nghĩa |
|---|---|
| `label_direction`, `excess_return_5d`, `forward_return_5d` | **Bản v4.** Dòng `head1_mask = 0` giữ giá trị v3 để code cũ không gặp NaN; **không dùng** những dòng này |
| `excess_return_5d_clip` | excess cắt ±15 điểm %: mục tiêu hồi quy |
| `sigma_idio60` | Độ dao động riêng (điểm %/phiên) dùng cho ngưỡng FLAT |
| `head1_mask` | 1 = nhãn hợp lệ. 995 dòng = 0, tất cả thuộc train, trước 10/2021 |
| `limit_lock_t` | Đóng cửa ở trần/sàn ngày t (4,0%). Không mua/bán được ở giá đó, nên phải bỏ khi tính lãi/lỗ. **Hiện chỉ là cờ:** chưa có code nào (metrics, cổng) dùng nó |
| `label_abs_5d` | Giá tăng/giảm tuyệt đối ±1% (chỉ lưu, không train; 62% mẫu cùng chiều với số đông mã cùng ngày) |
| `label_v3_old` | Nhãn v3, để so |
| `label_end_date` | Phiên t+5 |

Thay đổi ở head 2:
- `kich_ban` được gán lại theo nhãn v4.
- `head2_mask` = mask v3 **và** (nhãn v4 = nhãn v3), còn 73.691 dòng (v3: 79.331).
- Lý do: lời giải thích v3 có tiêu đề theo nhãn cũ. Muốn dùng lại các mẫu đổi nhãn thì phải viết lại riêng lời giải thích của chúng (khoảng 5,5 nghìn mẫu, `16_l2_rerun_prep.py` → `13_l2_run_fast.py`).

## 4. Dùng

- `finstar_train/data.py` mặc định đọc gói này:
  - Tự bỏ dòng `head1_mask = 0`.
  - Mốc fit/inner tính trên mọi dòng train, giống baseline v2.
- `finstar_train/heads.py`: `EXCESS_SCALE` đọc `labels.excess_scale_train` = **4,3367** (chỉ train, trên cột đã cắt).
- `metrics.py` của gói chỉ chấm dòng `head1_mask = 1`.
- **Không so MCC thẳng với v2/v3**, vì nhãn khác. So trong cùng v4.
- Dựng lại: `python data_v4/build_labels_v4.py && python data_v4/package_v4.py`. Có tự kiểm (sha nguồn, trung vị excess = 0, FLAT theo vol20 lệch ≤ 3 điểm, chạy lại ra cùng sha).
