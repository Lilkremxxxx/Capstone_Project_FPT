# Hồ sơ dữ kiện: nguồn GIÁ (OHLCV) và VĨ MÔ của FinSTAR

Hồ sơ này chỉ gom dữ kiện để viết báo cáo. Không có kết luận mới ngoài các phép kiểm ghi rõ ở từng chỗ.
Mọi con số chép từ nguồn, kèm tên file. Đường dẫn được giữ lại trong hồ sơ, báo cáo cuối sẽ tự bỏ.

## 0. Quy ước đọc hồ sơ

### 0.1. Viết tắt đường dẫn

| Viết tắt | Đường dẫn thật |
|---|---|
| `FC/` | PC1 `D:\Learning\FPT\Semester 9\AI Capstone\Final_Capstone\Capstone_Project_FPT\` |
| `TM/` | PC1 `D:\Learning\FPT\Semester 9\AI Capstone\Training_model\` |
| `NM/` | PC1 `D:\Learning\FPT\Semester 9\AI Capstone\New_method_training\` |
| `MP:` | minipc `/home/nhatbang/FPT_Capstone/` |
| `MP:finstar/` | minipc `/home/nhatbang/FPT_Capstone/finstar/` |

### 0.2. Bốn "ảnh chụp" dữ liệu, không trộn lẫn

Pipeline trên minipc chạy lại mỗi ngày nên số liệu trôi theo thời gian. Mỗi con số trong hồ sơ gắn một thẻ. **Không cộng, không trung bình giữa các thẻ.**

| Thẻ | Là gì | Dữ liệu đến | Quy mô chính |
|---|---|---|---|
| **[TL]** | Tài liệu `FC/OHLCV_MACRO_Process/`, cập nhật 11/10/2026 | 05/10/2026 | 80.832 dòng, 1.684 phiên, 75.672 mẫu |
| **[PC1]** | `TM/sources/Data_OHLC/`, xuất 20/10/2026 18:20 | 20/10/2026 | 81.360 dòng, 1.695 phiên, 76.189 mẫu |
| **[MP]** | minipc đang chạy, xuất 30/10/2026 18:20 (`MP:Data_Folder/Data_OHLC/`, `MP:finstar/ohlcv/out/`, `MP:finstar/macro/out_macro/`) | 30/10/2026 | 81.744 dòng, 1.703 phiên, 76.565 mẫu |
| **[V4]** | Bảng train `TM/FinSTAR_data_v4/data/finstar_train_table_v4_1.parquet` | 16/09/2026 | 79.676 dòng × 127 cột, 1.671 ngày |

Bốn khung mẫu này khác nhau thật, không phải lỗi chép:
- Pipeline OHLCV chỉ tính mẫu có đủ 60 phiên trước và 5 phiên sau, nên mẫu đầu là 04/05/2020.
- Bảng train [V4] có dòng từ 02/01/2020, do module BCTC và ground truth đóng khung mẫu.

### 0.3. Mức kiểm

- **ĐKL** = đã kiểm lại: chính phiên này đọc file dữ liệu hoặc code rồi đối chiếu.
- **CTL** = chỉ theo tài liệu: chép từ tài liệu, chưa tự đối chiếu.

### 0.4. Năm cảnh báo cần đọc trước

1. **`mt_*` dùng giá Mỹ cùng ngày (ĐKL, phát hiện trong phiên này, chưa có trong tài liệu dự án).** Các cột `mt_*` của nhóm macro lấy giá trị ngày d cho phiên d, trái quy tắc `d < t` của pipeline macro. MHQc 79 cột, model đã chấm test một lần, có 8 cột này. `MHQc_live` không có. Chưa đo riêng ảnh hưởng. Chi tiết ở mục 6.6.
2. **`Data.md` không khớp dữ liệu thật ở nhiều chỗ.** Danh sách 48 mã lệch 9 mã, tên 21 đặc trưng và 12 biến vĩ mô đều không có trong code. Chi tiết ở mục 9.
3. **Brent đã đổi cách làm sau tài liệu.** Tài liệu ghi "thay 9 ngày bằng FRED". Code hiện tại tắt việc thay (`brent_fred_replace: false`), 0 ngày bị thay. Chi tiết ở mục 5.4.
4. **`revisions.jsonl` không còn 0 dòng.** [TL] ghi 0 dòng ngày 08/10, [MP] có 14.748 dòng, toàn bộ từ SSI, gần hết là thống kê đặt lệnh. Chi tiết ở mục 3.6.
5. **Bộ slide `FinSTAR_DuLieu*.pptx` và `build_deck.js` không tìm thấy** trên PC1 lẫn minipc. Chi tiết ở mục 8.

---

## 1. Nguồn dữ liệu

### 1.1. Hai nhà cung cấp giá

Nguồn: `MP:finstar/ohlcv/config.yaml`, `datafetch/common.py`, `vietcap.py`, `ssi.py`, `FC/OHLCV_MACRO_Process/00_BAO_CAO_TONG_HOP_OHLCV_MACRO.md` mục 4.1. ĐKL cho cấu hình, CTL cho phần diễn giải.

| Tiêu chí | Vietcap (nguồn chính) | SSI iBoard (đối chiếu) |
|---|---|---|
| Endpoint | `https://iq.vietcap.com.vn/api/iq-insight-service/v1/company/{symbol}/price-history` | `https://iboard-api.ssi.com.vn/statistics/company/ssmi/stock-info` |
| Phân trang | 1.000 dòng/trang, kiểm số dòng so với `totalElements` | 40 dòng/trang, kiểm số dòng so với `paging.total` |
| Khung thời gian | `ONE_DAY` | ngày |
| Dữ liệu có | Giá gốc, giá điều chỉnh, tham chiếu/trần/sàn, khớp lệnh, thỏa thuận, khối ngoại chi tiết, sổ lệnh, số cổ phiếu lưu hành | Giá gốc, tham chiếu/trần/sàn, khối ngoại, số lệnh |

Cấu hình tải chung: từ 01/01/2020; timeout 60 giây; thử lại tối đa 6 lần với lùi theo cấp số nhân cho lỗi mạng, 5xx, JSON hỏng; 3 luồng; nghỉ 0,1 giây giữa các trang. Gặp 403/429 thì dừng ngay, không thử lại. `session_cutoff_hour: 17`: trước 17:00 giờ VN phiên hôm nay chưa coi là đã chốt, để không lưu số tạm.

- vnstock chỉ dùng lấy danh sách mã và sàn. README ghi vnstock đã rời PyPI (`MP:finstar/ohlcv/README.md`).
- HTTP dùng User-Agent giống trình duyệt cùng Origin/Referer của chính trang (config `fetch.http.user_agent`). Tài liệu [TL] mục 10 điểm 7 ghi chính sách "không giả trình duyệt" chỉ áp cho nguồn nhà nước và ngân hàng ở macro.

### 1.2. Quy mô theo ảnh chụp

| Chỉ tiêu | [TL] CTL | [PC1] ĐKL | [MP] ĐKL |
|---|---|---|---|
| Khoảng ngày | 02/01/2020 → 05/10/2026 | 02/01/2020 → 20/10/2026 | 02/01/2020 → 30/10/2026 |
| Số phiên | 1.684 | 1.695 | 1.703 |
| Số dòng `ohlcv_daily` | 80.832 | 81.360 | 81.744 |
| Số cột `ohlcv_daily` | 45 | 45 | 45 |
| `features_daily` | 80.832 × 25 | 81.360 × 27 | 81.744 × 27 |
| `features_explain` | không ghi số cột | 81.360 × 14 | 81.744 × 14 |
| `labels` | 75.672 | 76.189 × 9 | 76.565 × 9 |
| `annual_summary` | 336 | 336 × 13 | 336 × 13 |
| `macro_daily` | 1.684 × 47 | 1.695 × 47 | 1.703 × 47 |
| `macro_events` | 367 | 369 × 9 | 371 × 9 |
| `macro_series` | 22.703 | 22.831 × 11 | 22.926 × 11 |
| `flag_no_trade` | 540 | 551 | 559 |
| `flag_order_bad` | 0,16% (doc), không ghi số dòng tổng | 173 | 173 |
| Chia tập train / val / test / none | 55.274 / 5.123 / 14.335 / 940 | 55.274 / 5.123 / 14.852 / 940 | 55.274 / 5.123 / 15.228 / 940 |
| `y_5d = 1` | 51,80% | 51,73% | 51,74% |
| `is_flat` | 2,13% | 2,13% | 2,14% |

File `features_daily` tăng từ 25 lên 27 cột vì thêm `m_hilo`, `m_mom` (DECISIONS D27). File CSV gốc `MP:finstar/ohlcv/data/ohlcv_vn_2020_now_final.csv` có 60 cột (ĐKL): 20 cột chính, 28 cột bổ sung, 12 cột nguồn và cờ. README ghi "20 cột yêu cầu + 30 cột bổ sung + cột nguồn/cờ", lệch 2 cột so với code `reconcile.py`.

Sha `ohlcv_daily.csv` của [PC1] là `d82a1fc4…`, trùng sha nguồn nhãn v4 trong `NM/README.md` mục 4 (ĐKL).

**Bảng train [V4]** (ĐKL, đọc parquet): 79.676 dòng × 127 cột; 02/01/2020 → 16/09/2026; 48 mã, ITA có 1.176 dòng, vài mã ít dòng hơn nhẹ (ít nhất là LPB 1.661, VIB 1.664, DGC 1.665), đa số 1.671 dòng.

| Tập [V4] | Từ | Đến | Dòng |
|---|---|---|---|
| train | 02/01/2020 | 31/12/2024 | 59.889 |
| embargo_1 | 02/01/2025 | 08/01/2025 | 235 |
| val | 09/01/2025 | 30/06/2025 | 5.358 |
| embargo_2 | 01/07/2025 | 07/07/2025 | 235 |
| test | 08/07/2025 | 16/09/2026 | 13.959 |

### 1.3. Độ phủ theo năm

[MP], ĐKL, đọc `MP:Data_Folder/Data_OHLC/ohlcv_daily.csv`. Mẫu theo năm chép từ `MP:finstar/ohlcv/out/dq_report.md`. Cột cuối đếm từ parquet [V4].

| Năm | Dòng | Phiên | no_trade | order_bad | Giá lệch 2 nguồn (`flag_px_disagree`) | Mẫu hợp lệ | y_5d=1 | Dòng [V4] |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2020 | 12.096 | 252 | 28 | 17 | 721 | 8.083 | 63,70% | 12.068 |
| 2021 | 12.000 | 250 | 9 | 10 | 654 | 11.615 | 55,89% | 11.991 |
| 2022 | 11.952 | 249 | 0 | 2 | 0 | 11.933 | 44,94% | 11.952 |
| 2023 | 11.952 | 249 | 0 | 3 | 0 | 11.952 | 53,74% | 11.952 |
| 2024 | 12.000 | 250 | 69 | 0 | 0 | 11.926 | 48,70% | 11.926 |
| 2025 | 11.952 | 249 | 249 | 0 | 0 | 11.703 | 53,94% | 11.703 |
| 2026 | 9.792 | 204 | 204 | 141 | 0 | 9.353 | 43,45% | 8.084 |
| Tổng | 81.744 | 1.703 | 559 | 173 | 1.375 | 76.565 | 51,74% | 79.676 |

Phiên không giao dịch theo mã [MP], ĐKL:

| Mã | Số dòng | Từ | Đến |
|---|---:|---|---|
| ITA | 522 | 26/09/2024 | 30/10/2026 |
| LPB | 10 | 26/10/2020 | 06/11/2020 |
| VIB | 7 | 30/10/2020 | 09/11/2020 |
| DGC | 6 | 20/07/2020 | 27/07/2020 |
| VND | 6 | 31/03/2021 | 01/09/2021 |
| ACB | 5 | 02/12/2020 | 08/12/2020 |
| SHB | 3 | 06/10/2021 | 08/10/2021 |

[TL] ghi ITA 503 dòng, tổng 540. Khác biệt là ITA tăng thêm theo từng phiên từ 05/10 đến 30/10. 45 dòng còn lại gọi là "dòng chèn" (`flag_row_inserted`): phiên có trong lịch chung nhưng cả hai nguồn không có dòng.

### 1.4. Vũ trụ 48 mã

Danh sách chuẩn: `Stock_universe.json`, trùng `fetch.tickers` trong `ohlcv/config.yaml` (ĐKL).

| Nhóm trong `Stock_universe.json` | Số mã | Mã |
|---|---:|---|
| Ngân hàng | 12 | VCB, BID, CTG, TCB, MBB, ACB, VPB, HDB, STB, VIB, SHB, LPB |
| Bất động sản & Xây dựng | 7 | VHM, VIC, VRE, KDH, PDR, DXG, KBC |
| Thép & Vật liệu cơ bản | 3 | HPG, HSG, NKG |
| Công nghệ & Bán lẻ | 4 | FPT, MWG, FRT, PNJ |
| Hàng tiêu dùng & Thực phẩm | 3 | VNM, MSN, SAB |
| Năng lượng & Dầu khí | 4 | GAS, PLX, POW, PVD |
| Hóa chất & Phân bón | 3 | DGC, DCM, DPM |
| Vận tải biển & Hàng không | 3 | GMD, HAH, VJC |
| Chứng khoán | 3 | SSI, VND, VCI |
| Nhóm xử lý Survivorship Bias | 6 | NVL, HAG, BVH, SBT, CII, ITA |

Mô tả nhóm cuối trong file: "Từng thuộc top vốn hóa/VN30, từng khủng hoảng/sa sút/bị loại".

**Sàn** ([MP], ĐKL, `dim_stock.csv`): 47 mã `HSX`, 1 mã `UPCOM` là ITA. Vì vậy cách nói "48 mã HOSE" đúng với danh sách nghiên cứu, còn sàn hiện tại của ITA là UPCoM. `reconcile.suspended` khai báo ITA ngừng từ 25/09/2024.

Biên độ theo dòng ([MP], ĐKL, cột `band_pct`): 7%: 80.390 dòng; 10%: 922; 15%: 427; 20%: 5. Dòng 10% và 15% là giai đoạn mã còn ở HNX hoặc UPCoM trước khi chuyển sàn.

**Bốn cách chia ngành đang tồn tại, cần chọn một khi viết báo cáo:**

| Sơ đồ | Số nhóm | Nguồn | Dùng ở đâu |
|---|---:|---|---|
| `Stock_universe.json` | 10 (có nhóm survivorship) | Tay | Mô tả vũ trụ |
| `sector_map.csv` | 8 | ICB của vnstock (VCI) theo luật trong `sector/sector_map.py` | Module phản ứng ngành |
| Từ vựng `sector` trong `token_spec.json` | 7 + `<none>` | Gói token của nhóm | Đầu vào mô hình |
| `Data.md` mục 2 | ghi "10 nhóm", bảng dùng nhãn khác | `Data.md` | Không khớp danh sách thật |

Sơ đồ 8 nhóm (ĐKL, `acceptance_report.md` mục C6): Ngân hàng 12; Bất động sản 9 (DXG, ITA, KBC, KDH, NVL, PDR, VHM, VIC, VRE); Tiêu dùng và bán lẻ 8 (FRT, HAG, MSN, MWG, PNJ, SAB, SBT, VNM); Vật liệu cơ bản 6 (DCM, DGC, DPM, HPG, HSG, NKG); Dầu khí, năng lượng và tiện ích 4 (GAS, PLX, POW, PVD); Chứng khoán 3 (SSI, VCI, VND); Vận tải và hàng không 3 (GMD, HAH, VJC); Khác 3 (BVH, CII, FPT). FPT vào "Khác" vì Công nghệ chỉ có 1 mã, không đủ 3 mã tối thiểu mỗi nhóm.

**Survivorship: hai cách nói trái nhau, liệt kê cả hai.**
- `Stock_universe.json` và `Data.md` mục 1 gọi đây là "chống thiên kiến sống sót".
- `00_BAO_CAO...` mục 10 điểm 6 và Phase 9 mục 3 ghi: "48 mã là mã lớn đang giao dịch; chưa kiểm chứng thiên lệch chọn mẫu".
- Dữ kiện đã kiểm: danh sách không có mã đã hủy niêm yết. Mã yếu nhất là ITA, vẫn có trong dữ liệu và chuyển UPCoM.

### 1.5. Vận hành hằng ngày

Nguồn: `MP:finstar/daily.py`, `finstar/deploy/`, `MP:Script_auto_crawl/README.md`, `run.sh`, `systemd/`. ĐKL.

- Lịch: thứ Hai đến thứ Sáu, 18:00 và 20:00 giờ VN, qua timer `auto-crawl-ohlcv` (systemd người dùng). Lần 20:00 tự bỏ qua nếu 18:00 đã thành công. Khóa `flock` chống chạy chồng.
- 11 bước theo thứ tự: `ohlcv_incremental` → `ohlcv_build` → `ohlcv_validate` → `ohlcv_pipeline` → `ohlcv_acceptance` → `macro_refresh_vcb` → `macro_refresh_moit` → `macro_pipeline` → `export_db` → `pg_import` → `pg_verify`.
- Chỉ 2 bước làm mới VCB và MOIT là không bắt buộc: lỗi thì ghi cảnh báo và chạy tiếp. Bước bắt buộc lỗi thì dừng, không xuất dữ liệu nửa vời.
- Ghi đầu ra qua thư mục tạm rồi đổi tên nguyên tử. `Data_OHLC.prev` giữ một bản lùi.
- `logs/run_status.json`: 22 lần chạy gần nhất, 11 lần ok. Lần 30/10 18:01 đủ 11 bước, không cảnh báo. Có lỗi ở 27/10 18:00 (`macro_pipeline`) và 29/10 18:00 (`ohlcv_incremental`), cả hai lần 20:00 cùng ngày đều thành công.
- Đây là thay đổi sau [TL]: tài liệu 11/10 ghi "PostgreSQL DDL chưa chạy thử trên server thật"; `daily.py` đề ngày 17/10 đã có `pg_import`, `pg_verify` và lần 30/10 chạy thành công.

Giới hạn ghi trong `Script_auto_crawl/README.md`: job OHLCV chỉ là lớp bọc gọi `finstar/deploy/run_daily.sh`, các job news, bctc, bctn ngoài phạm vi hồ sơ này.

### 1.6. Nguồn giá bổ sung sau cùng (26/10/2026, ngoài pipeline `finstar/`)

Nguồn: `NM/26_10_2026_Data_method/README.md`. CTL, trừ cột đặc trưng ở mục 4.11.

- CafeF 48 mã, 2020 → 26/10/2026: tự doanh (từ 11/2022), thỏa thuận, thống kê đặt lệnh, khối ngoại và room.
- Lịch cơ cấu chỉ số VN30, VNDiamond, VNFin, FTSE Vietnam, MarketVector, VN100, VNX50 (2.102 dòng; dùng 154 sự kiện thêm/loại của 48 mã, bỏ 47 dòng nguồn dự báo).
- Nến 1 phút DNSE: 47 mã + VNINDEX/VN30, cổ phiếu từ 27/07/2026, chưa ghép vì nằm trong test.
- Ghép thành 15 cột `ext_*`, lùi 1 phiên: `ready_to_train_v4_4_ext.parquet`, sha `4baed21a…`.
- Chấm MHQc + `ext_*`: **không đạt** (TB −0,0085, 0/3 fold; `task_board.md` dòng T-023, CTL), giữ MHQc.

---

## 2. Quy trình xử lý theo thứ tự thời gian

Nguồn: `FC/OHLCV_MACRO_Process/phases/01…09` và `00_BAO_CAO...` mục 2. Toàn bộ mục này là **CTL, thẻ [TL]** trừ chỗ ghi khác. Mốc giờ là giờ hoàn tất file, UTC+7. Có 9 phase, nhiều hơn 8 phase ghi trong yêu cầu.

| Phase | Thời gian | Nội dung |
|---|---|---|
| 1 | 06/10 05:11 → 18:41 | OHLCV: thu thập 2 nguồn, hợp nhất từng ô |
| 2 | 06/10 18:27 → 18:41; chạy lại 07/10 22:52 → 23:14 | OHLCV: làm sạch, 21 đặc trưng, nhãn, cửa sổ, chia tập, nghiệm thu |
| 3 | 06/10 18:32 → 18:41 | OHLCV giai đoạn 2: định giá, event study, thẻ bằng chứng |
| 4 | 06/10 18:49 → 07/10 14:41 | Macro vòng 1: 6 nguồn, quy tắc thời điểm, 16 đặc trưng |
| 5 | 07/10 14:34 → 22:26 | Macro vòng 2: chẩn đoán SBV, crawl MOIT, Brent v2, phản ứng ngành |
| 6 | 07/10 22:47 → 08/10 02:15 | Macro vòng 3: Vietcombank, ghép OHLCV, `--market vnindex` |
| 7 | 08/10 02:50 → 02:54 | Macro vòng 4: chốt, tách hiệu ứng lịch, gói `macro-1.0.0` |
| 8 | 08/10 11:53 → 18:45 | Chẩn đoán khối lượng, snapshot, xuất database, bộ slide |
| 9 | 11/10 | Review độc lập dữ liệu đầu ra |

### Phase 1. Thu thập hai nguồn và hợp nhất

- **Vấn đề:** dữ liệu giá miễn phí sai âm thầm, một nguồn không tự phát hiện được lỗi.
- **Cách làm:** tải Vietcap và SSI, cache theo mã, hợp nhất từng ô theo 6 bước: gộp theo (mã, ngày); chọn OHLC; chọn tham chiếu/trần/sàn; chọn khối ngoại; dựng lưới đủ phiên; tính lợi suất.
- **Kết quả:** Vietcap 80.740 dòng, SSI 80.258, chung 80.211, chỉ Vietcap 529, chỉ SSI 47. Kết quả cuối 80.832 dòng; 0 ô trống trong 20 cột chính (trừ `return` phiên đầu); 0 vi phạm OHLC; 0 `close` ngoài trần/sàn.
- **Khớp hai nguồn:** close 99,69%, high 99,99%, low 99,98%, open 98,60%, ref 97,71%, ceiling/floor 99,91%, volume 38,61%, matched_value 30,10%.
- **Quyết định:** giữ khối lượng Vietcap. Ngày 12/04/2021 trần/sàn hỏng cả 48 mã ở hai nguồn nên tính lại từ ref. 7 giá tham chiếu chưa trừ cổ tức tiền được sửa bằng trung điểm trần/sàn, ví dụ DCM 05/07/2022: 32.000 → 30.200.
- **Bằng chứng:** `ohlcv/data/reconcile_report.txt`.

### Phase 2. Làm sạch, đặc trưng, nhãn, chia tập

- **Vấn đề:** biến bảng giá thành đầu vào mô hình mà không rò rỉ tương lai.
- **Cách làm:** dòng no_trade thành NaN (D2); sổ lệnh lỗi thành NaN cả 4 cột (D4); dựng `adj_close_pit` (D1); 21 đặc trưng + 12 cột giải trình; nhãn 5 phiên; cửa sổ [N, 60, 5]; chia tập theo thời gian, embargo 5 phiên; chuẩn hóa chỉ fit trên train.
- **Kết quả:** 75.672 mẫu (kỳ vọng 75.000–77.000: Đạt); `y_5d = 1` 51,80% (train 52,83%, val 55,53%, test 46,56%); `is_flat` 2,13%.
- **Rank IC:** `obi5` +0,0552 (t 5,55, lệch +0,0052 so với tham chiếu 0,050); `szr5` +0,0543; `hit_up5` +0,0302; `dist_lo252` +0,0365. IC `obi5` theo offset 0–4: 0,0552 / 0,0592 / 0,0452 / 0,0415 / 0,0357.
- **Walk-forward HGB 21 đặc trưng:** AUC 0,5070 / 0,5175 / 0,5115 / 0,5275, trung bình 0,5159 (Đạt); MCC lớn nhất +0,0405 (Không đạt, kỳ vọng < 0,03).
- **Tái lập:** chạy lần 2, SHA-256 mọi đầu ra trùng nhau.
- **Quyết định ngoài đặc tả:** D1–D29 trong `MP:finstar/ohlcv/DECISIONS.md`.

### Phase 3. Định giá, sự kiện, bằng chứng

- **Vấn đề:** nhánh giải trình và nhóm tin cần gắn sự kiện vào đúng phiên và có dữ kiện truy nguồn được.
- **Cách làm:** `valuation_inputs.parquet`; `annual_summary.parquet` 336 dòng; `calendar.map_to_session` (D21); `EventStudy` tính CAR và `abn_vol` (D22); thẻ bằng chứng nén gzip với `mtime=0` để SHA-256 tái lập (D20).
- **Kết quả:** 75.672 thẻ, 2.862.150 dữ kiện. [MP] ĐKL: 76.565 thẻ, 2.895.808 dữ kiện (`out/manifest.json`).
- **Quyết định:** thẻ chỉ chứa dữ kiện truy về được (mã, ngày) trong `out/`. Bản không nén khoảng 940 MB.

### Phase 4. Macro vòng 1

- **Vấn đề:** thu biến vĩ mô từ nguồn gốc và gắn đúng thời điểm khả dụng.
- **Cách làm:** kho `raw/` lưu mọi phản hồi kèm `.meta.json` (URL, tham số, SHA-256, `fetched_at`); gặp 401/403/captcha thì dừng; `avail_date` cho từng dòng; 16 đặc trưng + mặt nạ + tuổi dữ liệu.
- **Kết quả:** gộp thông báo SBV, bỏ 320 bản ghi cuối tuần, còn 1.565 thông báo. 333 bản ghi có giờ đăng thật, 325 đăng trước 09:00, sớm nhất 07:32, 8 bản đăng muộn lùi sang ngày sau.
- **Đối chiếu:** DXY so FRED 0,7664; S&P so FRED lệch lớn nhất 0,1189%; Brent so FRED 0,8289; VN-Index so trung bình 48 mã 0,9540 (1.683 phiên).
- **Quyết định:** "k phiên trước" của tỷ giá đổi thành "phiên VN thứ k trước d" (D4). Giữ UA mặc định cho FRED vì UA tùy biến làm FRED treo (D5). MAD = 0 thì dùng độ lệch chuẩn (D11).
- **Rào cản:** SBV trả 403 khi thăm dò thêm, đã dừng. Brent vòng 1 thay 27 ngày, quá rộng.

### Phase 5. Macro vòng 2

- **Vấn đề:** giả thuyết lỗ hổng SBV do cách truy vấn; chưa có chuỗi giá xăng; quy tắc Brent quá rộng.
- **Chẩn đoán SBV:** mỗi cửa sổ năm trả 196–283 bản ghi, `totalCount` bằng số bản ghi, `lastPage` = 1, không bị cắt. Truy vấn theo tuần, theo `dateCreated`, theo tiêu đề đều không ra bản ghi của ngày thiếu. Số thông báo nhảy cóc 369 → 383. **Giả thuyết bị bác bỏ:** cổng không lưu các bản ghi đó.
- **HTTP 403 ở yêu cầu thứ 5** lúc 07/10 14:35; dừng ngay, cooldown 6 giờ, không chạy `--backfill`.
- **MOIT:** URL gợi ý `/tim-kiem.html` trả 404; đường đúng `/?page=search`, các trang sau POST tới `/?module=Content.Listing&cmd=redraw`. Đọc `robots.txt` trước, UA tự khai báo, 1 yêu cầu/10 giây, ≤ 250 yêu cầu/lần. Kết quả 891 trang đọc, 169 trang có giá E5RON92, 674 trang lỗi đọc. E5RON92 159 kỳ, DO 0,05S 206 kỳ. Nhất quán nội tại 88/132 (E5) và 95/143 (DO). Xung đột cùng kỳ: 0.
- **Brent v2:** thay lợi suất khi đồng thời chênh > 0,05 và là ứng viên đổi hợp đồng (3 ngày làm việc cuối tháng, 2 ngày đầu tháng). Số ngày thay 27 → 9; 18 ngày giữ Yahoo gắn `spot_futures_gap`. 21/04/2020 (19,33 USD) giữ nguyên.
- **Phản ứng ngành:** 8 nhóm × 5 driver. Kiểm chứng: 81 bảng as_of, 15.059 lượt đợt đều có t*+5 ≤ as_of; 12 ô độ nhạy khớp `statsmodels` (sai khác 2,89e-15); 12 ô sự kiện khớp cài đặt thứ hai (9,99e-16).
- **Kết quả đo:** 89/1.888 ô p < 0,05 (4,7%) so với placebo 4,6% (p95 6,1%): không tách khỏi nhiễu.
- **Lãi suất điều hành:** cổng chỉ có 1 bản ghi (QĐ 1123/QĐ-NHNN ngày 16/06/2023: tái cấp vốn 4,5%, tái chiết khấu 3,0%). `ngayApDung` 19/03/2023 mâu thuẫn ngày ký nên dùng ngày trong tiêu đề 19/06/2023, gắn cờ.

### Phase 6. Macro vòng 3

- **Quyết định người dùng:** bỏ VietDataverse; số yêu cầu tới dịch vụ này trong mọi nhật ký: 0 (D31).
- **Vietcombank:** tiêu chí đặt trước khi xem kết quả (D34): lịch sử ≥ 2 năm, tương quan log-return ngày với SBV ≥ 0,8, chuỗi không đổi dài nhất ≤ 10 phiên, phủ đúng ngày ≥ 98%. Hỏi 1.733 ngày: 1.495 có số, 238 rỗng (2019: 49; 2020: 67; 2021: 60; 2022: 62). Kết quả: lịch sử ~6,67 năm Đạt; tương quan 0,1880 trên 961 cặp, chuỗi đứng yên 16 phiên, phủ 88,78% đều Không đạt. Tỷ giá giữ SBV ở trạng thái degraded, không hạ ngưỡng.
- **Ghép OHLCV:** `macro_X.npy` [75.672, 16]; thứ tự 0 ô lệch; 0 ô NaN mà mask = 0; scaler chỉ fit trên 1.245 ngày train (02/01/2020 → 24/12/2024); cắt cụt 200 mẫu: 0 lệch.
- **Trước/sau ghép (D39):** AUC (a) fold 2023 0,4914 → 0,5529; 2024 0,5207 → 0,5020; 2025 0,4967 → 0,5197; 2026 0,5913 → 0,5787. AUC đổi tới ±0,06 chỉ vì đổi tập dòng, nên tín hiệu mức ngày không bền. `DECISIONS.md` hiện tại [MP] ghi số khác: 0,5528; 0,4908; 0,5178; 0,5781.
- **`--market vnindex` (D25–D26):** `r_mkt` = ln(1 + ret VN-Index), ghi ra `out_vnindex/`. Tương quan r_mkt 0,9545 (1.683 phiên); `beta60` Pearson 0,8689, IC 0,0289 → 0,0259; `rs20` tương quan 0,9659, IC 0,0057 → 0,0057. Không chọn bản nào dựa trên IC, mặc định vẫn là trung bình đều.
- **Thẻ:** 51 thẻ, 76 dữ kiện đều `weak`, `use_in_explanation = false`, 0 strong.
- **Tái lập:** 30/30 file SHA-256 trùng; pytest macro 28/28, OHLCV 16/16 tại thời điểm đó.

### Phase 7. Macro vòng 4

- **Vấn đề:** mức tăng AUC đẹp có phải hiệu ứng lịch không.
- **Cách làm:** (c0) = 21 OHLCV + 12 macro sạch; (c1) = 21 + 16 macro; (c2) = c0 + tuổi/mặt nạ. Placebo hoán vị ngày 50 lần mỗi fold.
- **Kết quả:** +0,0751 của (c1) fold 2023 còn +0,0052 ở (c0), phân vị 44 của placebo. Bảng đầy đủ ở mục 5.8.
- **Quyết định:** phần macro đóng; 12/16 đặc trưng dùng được; 0 thẻ strong. Gói `macro-1.0.0` 17 file. `macro_context_text.parquet` 1.684 câu.

### Phase 8. Chẩn đoán khối lượng, snapshot, database, slide

- **Chẩn đoán khối lượng (`diag_volume.py`) trên 80.211 cặp:** Vietcap khớp so SSI khớp 38,61%; Vietcap tổng so SSI khớp 22,43%; tổ hợp có thỏa thuận của SSI 0%. Khớp theo năm: 2020 90,76%; 2021 97,46%; 2022 69,15%; 2023 0,03%; 2024 0%; 2025 0%; 2026 1,05%. SSI/Vietcap trung vị 0,9997; chênh tuyệt đối trung vị 2.525 cp; chỉ 1,15% độ chênh chia hết cho 100.
- **Đọc kết quả (suy luận, chưa có xác nhận nhà cung cấp):** Vietcap có phần lô lẻ mà SSI không có từ 2023. Chưa xác định nguồn nào đổi cách tính.
- **Giá mở cửa:** 1.122 ô lệch, đều ở 2020 (467) và 2021 (655). `shares_outstanding` đổi 8,5 lần/mã (trung vị), 4/48 mã không đổi.
- **Tải tăng dần:** lưu JSON gốc kèm SHA-256 vào `data/snapshots/vietcap/<ngày>/`, so ô số với cache, ghi thay đổi vào `revisions.jsonl`. Lần chạy 08/10: 0 dòng. Xem mục 3.6 cho số hiện tại.
- **Database:** 9 bảng, 34 kiểm tra toàn vẹn, không xuất tensor, scaler, evidence cards.
- **Slide:** xem mục 8.

### Phase 9. Review độc lập

Phương pháp: tự tính lại từ dữ liệu gốc rồi so file đầu ra.

| Kiểm tra | Kết quả [TL] |
|---|---|
| Nhãn tính lại cho 75.672 mẫu | Đạt, sai số lớn nhất 5e-16 |
| Chia tập: nhãn train kết thúc trước ngày đầu val; nhãn val trước ngày đầu test | Đạt |
| `windows_X`: 0 NaN, 0 inf; tính lại 300 mẫu | Đạt, sai số 2,1e-7 |
| Scaler OHLCV tái tạo `features_z` | Đạt, sai số 1,2e-7 |
| `ohlcv_clean`: OHLC, trần/sàn, volume ≤ 0, trùng, `return` so `close/ref − 1` | Đạt, đều 0 |
| Macro: tính lại 11 đặc trưng từ `macro_series_clean` theo `avail_date` | Đạt, sai số 4e-8, cùng mẫu NaN |
| PIT: `obs_date` Mỹ ≥ t; VN-Index > t | Đạt, 0 vi phạm, tuổi Mỹ 1–4 ngày |
| SHA-256: 15 file `ohlcv/out`, 17 file `handover_macro`, 9 CSV `db_export`; SQLite `integrity_check` | Đạt |
| `db_export`: 34/34 kiểm tra manifest | Đạt |
| Thẻ bằng chứng: lấy mẫu khoảng 50 thẻ so `features_raw` | Đạt, chỉ là kiểm tra mẫu |
| Test macro | Đạt, 29/29 |
| Test OHLCV | Chưa chạy lại trong phiên này |

Kết luận của phiên review: kỹ thuật chuẩn và nhất quán, đủ tốt vào giai đoạn 3, với điều kiện xử lý NaN, chú ý `fown_chg20`, dùng AUC hoặc MCC thay độ chính xác thô. Chưa thể khẳng định chuẩn về nguồn gốc vì chưa đối chiếu nguồn chính thức.

Đính chính của phiên này: ρ = 0,207 trên slide 18 là đúng. Ghi chú diễn giả cũ của slide 16 viết "Vietcap thiếu phiên ATC" là sai, đã viết lại. Lưu ý: comment trong `config.yaml` (`atc_volume_ratio`) và docstring `reconcile.py` hiện vẫn còn cách nói "thiếu ATC" (ĐKL).

---

## 3. Xử lý giá điều chỉnh và đối soát

### 3.1. Lợi suất `return`

Nguồn: `MP:finstar/ohlcv/datafetch/reconcile.py`. ĐKL.

| Trường hợp | Công thức | `ret_method` | Số dòng [MP] | Số dòng [PC1] |
|---|---|---|---:|---:|
| Biên độ thường 7% hoặc 10%, hoặc dòng đã tính lại trần/sàn | `close/ref − 1` | `close/ref` | 80.770 | 80.394 |
| UPCoM và ngày chuyển sàn | Lợi suất điều chỉnh close-to-close của nhà cung cấp (Vietcap, thiếu thì SSI, thiếu nữa thì `close/prev_close − 1`) | `vendor_adj` | 415 | 415 |
| Phiên không giao dịch | 0 | `no_trade` | 559 | 551 |

Giá tham chiếu của sàn đã phản ánh cổ tức và chia tách ngày giao dịch không hưởng quyền, nên `close/ref − 1` giữ được lợi suất thật qua sự kiện doanh nghiệp. Pipeline không có bảng sự kiện doanh nghiệp riêng cho giá.

### 3.2. `adj_close_pit`

Nguồn: `MP:finstar/ohlcv/pipeline/clean.py`, `DECISIONS.md` D1, D2, D19. ĐKL.

- Công thức: `adj_close_pit` = exp(cumsum ln(1 + return)) theo từng mã. Neo bằng 1 ở phiên đầu. `return` phiên đầu NaN được coi là 0.
- Dòng no_trade: tính xong tích lũy rồi mới đặt NaN, nên chuỗi nối tiếp qua khoảng trống.
- Vì sao không dùng giá điều chỉnh của nhà cung cấp: giá đó neo ở phiên cuối, mức giá có yếu tố hậu nghiệm. Tỷ lệ A_t/A_s của hai bản trùng nhau (sai số ~1e-14, D1), nhưng bản neo phiên đầu không phụ thuộc phiên cuối, nên test cắt dữ liệu tại t có ý nghĩa thật.
- Mọi đặc trưng chỉ dùng tỷ lệ của A. Mức A không có ý nghĩa giá.
- Cột `adj_open/high/low/close` và `adj_factor` trong CSV gốc do `reconcile.py` dựng lùi từ phiên cuối, **không xuất** sang database.

Bằng chứng rò rỉ của giá điều chỉnh ngược (`MP:FinSTAR_data_v2_2026-10-19/01_THAY_DOI_DU_LIEU.md`, CTL): log(giá điều chỉnh / giá thô) nhảy bậc đúng ngày GDKHQ: FPT tháng 6 hằng năm +0,15; ACB hằng năm +0,17 đến +0,26. Phần "biết trước" có IC theo ngày −0,058 trên train (t ≈ −5), 0,000 trên val. Slot `close` bị bỏ ở v2.

Lý do nhãn v4 dùng `adj_close_pit` (`NM/01_THAY_DOI_DU_LIEU_V4.md`, CTL): ngày 16/09/2026 giá vnstock lệch trung vị 0,71 điểm % so với `adj_close_pit`.

### 3.3. Đối soát Vietcap và SSI

Nguồn: `reconcile.py`, `config.yaml → reconcile`. ĐKL.

| Tham số | Giá trị | Ý nghĩa |
|---|---|---|
| `match_rtol` / `match_atol` | 1e-6 / 0,5 | Hai ô coi là khớp |
| `atc_volume_ratio` | 1,05 | Volume SSI lớn hơn hơn 5% (tên biến cũ, xem Phase 9) |
| `band_tol` | 0,001 | Trần/sàn phải bao high/low, sai ±0,1% |
| `ref_mid_tol` | 0,01 | \|trung điểm trần/sàn / ref − 1\| tối đa |
| `bad_day_share` | 0,2 | Trên 20% số mã hỏng trần/sàn thì cả ngày coi là hỏng |
| `max_stale_sessions` | 0 | Thiếu phiên gần nhất là lỗi tải, dừng |

Luật chọn OHLC:
1. Hai nguồn khớp: giữ, ghi `both`.
2. Lệch: chọn nguồn hợp lệ (low ≤ open, close ≤ high, low > 0).
3. Cả hai hợp lệ: ưu tiên nguồn có close bằng ref phiên sau.
4. Vẫn hòa: lấy SSI nếu volume SSI lớn hơn Vietcap hơn 5%.

**Lưu ý chính xác:** luật 5% chỉ chạy khi giá hai nguồn **lệch**. Giá khớp thì giữ volume Vietcap, kể cả khi volume hai nguồn khác nhau. `Data.md` và `00_BAO_CAO...` viết gọn "lấy SSI khi SSI lớn hơn hơn 5%" nên dễ hiểu là áp cho mọi dòng.

Khớp hai nguồn, cả hai ảnh chụp:

| Trường | [TL] CTL | [MP] ĐKL | Số ô lệch [MP] |
|---|---:|---:|---:|
| open | 98,60% | 98,6178% | 1.121 |
| high | 99,99% | 99,9914% | 7 |
| low | 99,98% | 99,9840% | 13 |
| close | 99,69% | 99,6942% | 248 |
| volume | 38,61% | 38,2053% | 50.118 |
| matched_value | 30,10% | 29,7963% | 56.938 |
| ref_price | 97,71% | 97,7214% | 1.848 |
| ceiling/floor | 99,91% | 99,9063% | 76 |
| foreign_buy_vol | không ghi | 91,8907% | 6.577 |
| foreign_sell_vol | không ghi | 89,2040% | 8.756 |
| foreign_buy_val | không ghi | 64,0375% | 29.167 |
| foreign_sell_val | không ghi | 62,2694% | 30.601 |

Cặp dòng: [TL] Vietcap 80.740, SSI 80.258, chung 80.211, chỉ VC 529, chỉ SSI 47. [MP] Vietcap 81.652, SSI 81.151, chung 81.104, chỉ VC 548, chỉ SSI 47.

Nguồn cuối ([MP] ĐKL, phần sau của `reconcile_report.txt`):

| Cột | both | vc | ssi | none |
|---|---:|---:|---:|---:|
| `src_ohlcv` | 79.729 | 1.921 | 49 | 45 |
| `src_band` | 79.209 | 2.396 | 94 | 45 |
| `src_foreign` | 80.763 | 889 | 47 | 45 |

[TL] `src_ohlcv`: both 78.834, vc 1.904, ssi 49, none 45. [PC1]: both 79.351, vc 1.915, ssi 49, none 45.

Cờ ([MP] ĐKL; [TL] trùng cho các cờ có ghi): `flag_row_inserted` 45; `flag_ref_fixed` 7; `flag_band_computed` 49; `flag_foreign_disagree` 341; `foreign_zero_confirmed` 2.879; `flag_px_disagree` 1.375; `m_foreign` 31.

### 3.4. Trần, sàn, bước giá

Nguồn: `config.yaml`, `reconcile.py`. ĐKL.

- Chọn nguồn có trần/sàn > 0, bao được high/low, và ref bằng trung điểm.
- Trần/sàn hợp lệ nhưng ref lệch: ref = trung điểm, cờ `flag_ref_fixed`, giữ bản gốc ở `ref_price_src`.
- Hỏng cả hai nguồn: tính lại từ ref theo biên độ và bước giá, cờ `flag_band_computed`.
- Suy biên độ từ (trần − sàn)/(2·ref): dưới 0,05 không xác định; dưới 0,085 là 7%; dưới 0,125 là 10%; dưới 0,17 là 15%; dưới 0,25 là 20% (ngày đầu niêm yết HOSE).
- Bước giá HOSE (biên độ 7%): giá < 10.000 bước 10; < 50.000 bước 50; còn lại bước 100. Sàn khác bước 100.
- Kiểm đầu ra: 0 `close` ngoài trần/sàn ở cả [TL], [MP].
- `validate_ohlcv.py` [MP] cảnh báo: HNX/UPCoM close không bội 100: 2 dòng; `foreign_current_room` < 0: 1 dòng (`out/acceptance_report.md`).

### 3.5. `no_trade`

- Định nghĩa: `volume` ≤ 0 sau hợp nhất. Trong CSV, dòng này được điền bù (giá = close gần nhất, volume 0, return 0).
- Trong `ohlcv_clean`: toàn bộ giá, khối lượng, sổ lệnh, khối ngoại thành NaN, kể cả ref/trần/sàn (D2).
- Mẫu huấn luyện loại mọi cửa sổ chạm no_trade: t−59..t và t+1..t+5 (D12). Test `test_no_trade_never_touched` kiểm điều này.
- Mã thiếu phiên gần nhất là lỗi tải, không được biến thành no_trade giả: `reconcile.py` dừng với lỗi, trừ mã khai báo `suspended` (ITA). Nếu ITA có khối lượng sau ngày khai báo thì cũng dừng để người rà lại.

### 3.6. Sổ lệnh lỗi và nhà cung cấp sửa số

`flag_order_bad` (D4): chỉ xét phiên có giao dịch. Một trong 4 cột sổ lệnh ≤ 0 hoặc thiếu, hoặc B < V hoặc S < V, hoặc ngày thuộc `order_bad_dates` (hiện `2026-10-01`, hai nguồn lệch) thì NaN cả 4 cột.

| Lý do [MP], `dq_report.md` | Số dòng |
|---|---:|
| Tổng `flag_order_bad` | 173 |
| Sổ lệnh ≤ 0 hoặc thiếu | 102 |
| order_vol < volume (lô lẻ) | 126 |
| Ngày 01/10/2026 | 47 |

Các lý do chồng nhau. [TL] ghi "126 dòng, ngày 01/10/2026 hai nguồn lệch 47 dòng", tỷ lệ 0,16%. `validate_ohlcv.py` [MP] ghi 113 dòng vì chỉ xét phía mua.

`revisions.jsonl` (ĐKL, `MP:finstar/ohlcv/data/revisions.jsonl`):

| Chỉ tiêu | Giá trị |
|---|---|
| Lần chạy 08/10 [TL] | 0 dòng |
| Hiện tại [MP] | 14.748 dòng, toàn bộ nguồn `ssi`, 47 mã |
| Ngày phát hiện | 16/10 → 30/10/2026 |
| Phiên bị sửa | 15/10 → 29/10/2026 |
| Trường | `totalBuyTrade`, `totalBuyTradeVol`, `totalSellTrade`, `totalSellTradeVol` mỗi trường 3.601; `foreignBuyVolDeal` 344 |

Điều này cho thấy thống kê đặt lệnh của SSI còn đổi sau ngày giao dịch, ủng hộ quyết định không dùng số sổ lệnh cùng ngày (mục 6.4). Phần giá không có dòng sửa nào trong file này.

Sự kiện quyền trong tải tăng dần (`datafetch/incremental.py`): nếu trường giá điều chỉnh (…`Adjusted`) đổi thì đó là sự kiện cổ tức, chia tách làm đổi cả lịch sử, không phải nhà cung cấp sửa số. Khi đó tải lại toàn bộ lịch sử mã, không nối thêm.

---

## 4. Feature engineering

### 4.0. Bản đồ các nhóm cột

Tên nhóm lặp lại ở nhiều tài liệu với số cột khác nhau. Bảng này tách rõ. Nguồn: `NM/token_features_v3/token_spec.json`, `MP:finstar/ohlcv/pipeline/features.py`, `TM/finstar_train/features.py`. ĐKL.

| Nhóm | Số cột | Là gì | Dùng ở đâu |
|---|---:|---|---|
| `tech` | 22 | 21 đặc trưng OHLCV của pipeline + `m_foreign` | Token mô hình, bảng `features_daily` |
| `trade` | 6 | Tỷ lệ trong ngày và khối ngoại theo giá trị | Token mô hình |
| `macro` (token) | 23 | 8 `mt_*` + 12 finstar + 3 lãi suất điều hành | Token mô hình |
| `cal` | 3 | Lịch quý, mùa báo cáo, Tết | Token mô hình |
| `tabular_safe` | 6 | `daily_return` + 5 số liệu tin | Bảng train |
| Macro pipeline | 16 | 12 dùng, 4 tắt | `macro_X.npy` của `finstar/macro` |
| Lớp giải trình | 12 | Không vào mô hình | `features_explain`, thẻ bằng chứng |
| "15 đặc trưng OHLCV" | 15 | Tính từ `ohlcv_window`, dùng ở T0b và `--feat-token` của T1 | Baseline cũ |
| `ext_*` | 15 | Dữ liệu CafeF và lịch chỉ số, lùi 1 phiên | Thử nghiệm 26/10, không đạt |

Baseline LightGBM dùng 106 đặc trưng: 6 + 22 + 6 + 18 (esg) + 18 (media) + 8 (bctc) + 23 + 3 = 104, cộng `ticker_id`, `sector_id` (`TM/FinSTAR_data_v4/baseline/BASELINE_README.md`, CTL, phép cộng ĐKL).

### 4.1. Ký hiệu

Nguồn: `MP:finstar/ohlcv/out/DATA_DICTIONARY.md`, trùng code `features.py`. ĐKL.

- A = `adj_close_pit`; r = ln(1 + return); V = volume khớp lệnh (cổ phiếu).
- B, S = `buy_order_vol`, `sell_order_vol`; Bc, Sc = `buy_order_count`, `sell_order_count`.
- `r_mkt` = trung bình đều r của các mã có giao dịch thật ở ngày t (bản `out/`, không phải VN-Index).
- Mọi cửa sổ trượt chạy theo từng mã trên lịch phiên chung; `min_periods` bằng độ dài cửa sổ trừ khi ghi khác.
- Phiên `flag_no_trade` là thiếu, không forward-fill, không điền 0 hay trung bình.

### 4.2. Tech 22 cột

Cửa sổ lấy từ `config.yaml → features`. Cột `center / scale` là tham số chuẩn hóa token trong `token_spec.json`. Cột IC là Rank IC với `fwd_ret_5d` [MP] (`out/acceptance_report.md`, 324 ngày offset 0 với đa số cột; `hit_up5` 280, `hit_dn5` 136, `mom_120_20` 316, `dist_*` 300).

| Tên | Nhóm | Công thức | Cửa sổ | Ý nghĩa | Khi nào NaN | center / scale | IC (t) |
|---|---|---|---|---|---|---|---|
| `obi5` | Sổ lệnh | TB của (B−S)/(B+S) | 5, tối thiểu 4 | Mất cân bằng khối lượng đặt mua/bán cả ngày | < 4/5 phiên có sổ lệnh hợp lệ | −0,03465 / 0,06798 | +0,0537 (5,42) |
| `szr5` | Sổ lệnh | TB của ln((B/Bc)/(S/Sc)) | 5, tối thiểu 4 | Cỡ lệnh mua bình quân so với cỡ lệnh bán | Như `obi5` | −0,20595 / 0,26423 | +0,0526 (5,07) |
| `hit_up5` | Sổ lệnh | Đếm phiên `close ≥ ceiling_price` | 5 | Số lần đóng cửa kịch trần | Có phiên thiếu | 0 / 0,37386 | +0,0297 (2,44) |
| `hit_dn5` | Sổ lệnh | Đếm phiên `close ≤ floor_price` | 5 | Số lần đóng cửa kịch sàn | Có phiên thiếu | 0 / 0,40208 | −0,0167 (−0,86) |
| `ret5` | Giá | ln(A_t / A_{t−5}) | 5 | Lợi suất ngắn hạn | Đầu mút thiếu | 0,00334 / 0,04184 | −0,0136 (−1,11) |
| `ma20gap` | Giá | A_t / MA20(A) − 1 | 20 | Khoảng cách giá với trung bình ngắn | Thiếu phiên | 0,00585 / 0,04825 | +0,0109 (0,82) |
| `ma20_50` | Giá | MA20(A) / MA50(A) − 1 | 20, 50 | Xu hướng trung hạn | Thiếu phiên trong 50 | 0,00947 / 0,05110 | +0,0106 (0,76) |
| `mom_120_20` | Giá | ln(A_{t−20} / A_{t−120}) | 120, bỏ 20 | Động lượng bỏ tháng gần nhất | Đầu mút thiếu | 0,05867 / 0,23343 | +0,0221 (1,48) |
| `dist_hi252` | Giá | A_t / max(A) − 1 | 252, tối thiểu 200 | Khoảng cách tới đỉnh 1 năm, ≤ 0 | < 200 phiên | −0,13859 / 0,15154 | +0,0213 (1,33) |
| `dist_lo252` | Giá | A_t / min(A) − 1 | 252, tối thiểu 200 | Khoảng cách tới đáy 1 năm, ≥ 0 | < 200 phiên | 0,44813 / 0,84439 | +0,0352 (2,35) |
| `gap` | Giá | ln(open_t / ref_price_t) | 1 | Khoảng trống giá mở cửa so tham chiếu | Phiên thiếu | 0 / 0,01256 | +0,0165 (1,62) |
| `vol20` | Biến động | Độ lệch chuẩn mẫu (ddof=1) của r | 20 | Biến động ngày | Thiếu phiên | 0,02058 / 0,01023 | +0,0071 (0,47) |
| `bbw` | Biến động | 2·2·std20(A) / MA20(A) | 20, k=2 | Độ rộng dải Bollinger | Thiếu phiên | 0,13201 / 0,08845 | +0,0193 (1,36) |
| `logval20` | Thanh khoản | ln(TB của `matched_value`) | 20 | Thanh khoản khớp lệnh | Thiếu phiên | 25,51445 / 1,01529 | −0,0121 (−0,95) |
| `volratio` | Thanh khoản | V_t / TB(V_{t−20..t−1}) | 20 trước t | Đột biến khối lượng | Thiếu V_t hoặc phiên trong cửa sổ | 0,90689 / 0,42320 | +0,0056 (0,52) |
| `size` | Quy mô | ln(`market_cap`) | 1 | Quy mô vốn hóa | Phiên thiếu | 31,25276 / 1,46970 | −0,0245 (−1,51) |
| `beta60` | Thị trường | cov(r, r_mkt) / var(r_mkt), tính bằng mô-men trượt (D6) | 60 | Beta so `r_mkt` | Thiếu phiên | 0,99625 / 0,39490 | +0,0287 (1,75) |
| `rs20` | Thị trường | Σ20 r − Σ20 r_mkt | 20 | Sức mạnh tương đối | Thiếu phiên | −0,00617 / 0,07365 | +0,0065 (0,47) |
| `fnet5` | Khối ngoại | Σ5(foreign_buy_vol − foreign_sell_vol) / Σ5 V | 5 | Mua ròng khối ngoại | Thiếu phiên | −0,00078 / 0,25665 | −0,0121 (−1,26) |
| `fown` | Khối ngoại | `foreign_owned_pct` | 1 | Tỷ lệ sở hữu nước ngoài (0–1) | Phiên thiếu, phiên chỉ có ở SSI | 0,20333 / 0,14525 | −0,0037 (−0,34) |
| `fown_chg20` | Khối ngoại | fown_t − fown_{t−20} | 20 | Thay đổi sở hữu ngoại | Đầu mút thiếu | −0,00006 / 0,01114 | +0,0031 (0,34) |
| `m_foreign` | Mặt nạ | Xem 4.3 | 5 | Cờ dữ liệu khối ngoại chưa chắc | Không | nhị phân | Không tính |

- Ghi chú `D8`: `hit_up5`, `hit_dn5` so đúng giá nguyên VND, không dung sai.
- Ghi chú `D7`: thống kê trượt NaN nếu có bất kỳ phiên thiếu trong cửa sổ. `ret5`, `mom_120_20`, `fown_chg20` chỉ NaN khi đầu mút thiếu.
- Ghi chú `bbw` và `vol20`: Spearman 0,7955 trên train. `feature_selection.json` [MP]: không có cặp nào vượt ngưỡng 0,8. VIF cao nhất `ma20gap` 4,754, `ret5` 3,591, `vol20` 3,427, `mom_120_20` 3,181; thấp nhất `gap` 1,083 (49.551 dòng).
- Kiểm công thức: `test_formulas.py` tính tay bằng vòng lặp Python thuần tại 3 ca (FPT 15/06/2023, HPG 10/11/2021, VIB 14/03/2025), sai số tương đối 1e-5.
- Tỷ lệ NaN trên mẫu hợp lệ [MP] (`dq_report.md`): `dist_hi252`, `dist_lo252` 7,43%; `mom_120_20` 2,61%; `fown`, `fown_chg20` 0,12%; các cột còn lại 0%.

### 4.3. Mặt nạ

| Tên | Ý nghĩa | Vào mô hình? |
|---|---|---|
| `m_orderbook` | 1 nếu `obi5` hoặc `szr5` NaN | Không có trong `tech` |
| `m_foreign` (features) | 1 nếu một đặc trưng ngoại NaN, hoặc trong 5 phiên gần nhất có dòng khối ngoại = 0 chưa xác nhận (D10) | Có, cột thứ 22 của `tech` |
| `m_foreign` (`ohlcv_clean`) | 1 nếu mua = bán = 0 và `foreign_zero_confirmed` ≠ 1 | Không |
| `m_hilo` | 1 nếu `dist_*` NaN, 12,49% dòng (D27) | Không |
| `m_mom` | 1 nếu `mom_120_20` NaN, 7,81% dòng (D27) | Không |
| `flag_order_bad` | Xem 3.6 | Không |

Trong gói token, mọi mask quy ước **1 = có dữ liệu**, thiếu thì giá trị = 0 và mask = 0 (`01_THAY_DOI_DU_LIEU.md` mục 4). Quy ước này ngược với `m_*` của pipeline OHLCV, nơi 1 = thiếu.

### 4.4. Trade 6 cột

Công thức lấy từ `MP:New_method_training/Seperate_task/b2/build_live_features.py` dòng 61–64, bản dựng lại cho live. **Script gốc `build_token_features.py` không tìm thấy** trên PC1 và minipc. Bản live có chế độ `--check` so với token train nhưng phiên này chưa đọc kết quả. Mức kiểm: ĐKL cho code live, chưa kiểm khớp với token gốc.

| Tên | Công thức | Ý nghĩa | center / scale |
|---|---|---|---|
| `close_vs_ref` | close / ref − 1 | Lợi suất so tham chiếu | 0 / 0,01661 |
| `range_vs_ref` | (high − low) / ref | Biên độ trong phiên | 0,02577 / 0,01685 |
| `body_vs_ref` | (close − open) / ref | Thân nến | 0 / 0,01629 |
| `log_matched_value` | ln(`matched_value`), chỉ khi > 0 | Thanh khoản ngày | 25,42107 / 1,10501 |
| `foreign_net_share` | (foreign_buy_val − foreign_sell_val) / matched_value | Mua ròng ngoại theo giá trị | −0,00001 / 1,30410 |
| `foreign_gross_share` | (foreign_buy_val + foreign_sell_val) / matched_value | Tổng giao dịch ngoại theo giá trị | 0,14308 / 2,37528 |

### 4.5. Lớp giải trình 12 cột

Không vào mô hình. Nguồn `DATA_DICTIONARY.md`, `features.py`. ĐKL.

| Tên | Công thức | Ý nghĩa |
|---|---|---|
| `rsi14` | RSI Wilder, ewm(alpha=1/14, adjust=False) phần tăng/giảm của r; 100·G/(G+L) | Quá mua/quá bán |
| `macd_h` | (EMA12(A) − EMA26(A) − EMA9 của hiệu) / A | Histogram MACD chuẩn hóa |
| `pctb` | (A − (MA20 − 2sd)) / (2·2sd) | %B Bollinger |
| `ma50gap` | A_t / MA50(A) − 1 | Khoảng cách với MA dài |
| `obv20` | Σ20 sign(r)·V / Σ20 V | OBV chuẩn hóa |
| `fnet20` | Σ20(foreign_buy_vol − foreign_sell_vol) / Σ20 V | Mua ròng ngoại dài hơn |
| `rng20` | TB 20 phiên của ln(high/low) | Biên độ trong phiên |
| `downvol20` | sqrt(TB 20 phiên của min(r,0)²) | Biến động chiều giảm |
| `ret1` | r_t | Lợi suất ngày |
| `ret20` | ln(A_t / A_{t−20}) | Lợi suất 1 tháng |
| `ret60` | ln(A_t / A_{t−60}) | Lợi suất 3 tháng |
| `obc5` | TB 5 phiên (tối thiểu 4) của (Bc−Sc)/(Bc+Sc) | Mất cân bằng số lệnh |

### 4.6. "15 đặc trưng OHLCV" của T0b

Nguồn: `TM/finstar_train/features.py` hàm `ohlcv_features`, `TM/t1/model_t1.py` (`N_FEAT = 15`). ĐKL. Đầu vào là cửa sổ `ohlcv_window` W[N, 60, 5], kênh o, h, l, c, v; giá đã chia cho close phiên cuối nên c cuối = 0.

| Tên | Công thức | Ý nghĩa |
|---|---|---|
| `ret_1`, `ret_5`, `ret_10`, `ret_20`, `ret_59` | c[−1] − c[−1−k] | Lợi suất log k phiên |
| `vol_20` | std của 20 hiệu c gần nhất | Biến động 20 phiên |
| `vol_60` | std của toàn bộ 59 hiệu c | Biến động cả cửa sổ |
| `range_5`, `range_20` | TB của (h − l) 5, 20 phiên | Biên độ trung bình |
| `gap_1` | o[−1] − c[−2] | Khoảng trống phiên cuối |
| `dist_high` | max(h) − c[−1] | Khoảng cách tới đỉnh 60 phiên |
| `dist_low` | c[−1] − min(l) | Khoảng cách tới đáy 60 phiên |
| `volz_1` | v[−1] | Kênh khối lượng phiên cuối |
| `volz_5` | TB của v 5 phiên | Kênh khối lượng 5 phiên |
| `vol_trend` | TB v 5 phiên − TB v 20 phiên | Xu hướng khối lượng |

Mâu thuẫn nhỏ: `PLAN_PC1_T0_T1.md` ghi "lợi suất 1/5/10/20/60 phiên", code là 59. Docstring ghi "V đã z-score", trong khi kênh thật là ln((V+1)/(VMA+1)) (xem 4.7). T1 chuẩn hóa nhóm này qua `BatchNorm1d(15)`, chỉ học trên train (`TM/task_board.md` mục A2).

### 4.7. Cửa sổ chuỗi: hai tensor khác nhau

Cùng hình [60, 5] nhưng khác nguồn và khác công thức. ĐKL (đọc code và kiểm trên parquet).

| Tiêu chí | `windows_X.npy` (pipeline OHLCV) | `ohlcv_window` (bảng train [V4]) |
|---|---|---|
| Nguồn giá | Vietcap + SSI đã hợp nhất, `ohlcv_clean` | `stock_prices_vnstock.csv`, giá vnstock |
| Code | `MP:finstar/ohlcv/pipeline/windows.py` | `MP:Data_Folder/Data_BCTC/code/scripts/finstar/04_package_and_audit.py` |
| Số mẫu | 76.565 [MP], từ 04/05/2020 | 79.676 [V4], từ 02/01/2020 |
| Kênh giá | ln(open/ref), ln(high/ref), ln(low/ref), ln(close/ref) theo ref của từng phiên | ln(x / close_t), chia cho close phiên cuối cửa sổ |
| Kênh khối lượng | ln(V_k / MA20(V)_{k−1}), MA của các phiên trước | ln((V+1) / (VMA20+1)) |
| Kiểm [V4] | [TL]: 0 NaN, 0 inf | 0 NaN, 0 inf; \|close cuối\| lớn nhất = 0; 0 cửa sổ bị đệm ở đầu (kiểm bằng hai dòng đầu cửa sổ) |

Mô hình thật đọc `ohlcv_window`. Nhóm `tech` thì đến từ `features_daily` của pipeline OHLCV. Vì vậy một mẫu trong mô hình dùng hai nguồn giá khác nhau.

Hàm phụ `windows.build_variant` trong `windows.py` tạo biến thể chia theo close phiên đầu cửa sổ, cho thí nghiệm CH1.

### 4.8. Macro: xem mục 5

Nhóm macro có hai hệ thống, ghi riêng ở mục 5.1.

### 4.9. Cal 3 cột

Công thức lấy từ `build_live_features.py` hàm `cal`, bản dựng lại. ĐKL với code live.

| Tên | Công thức | Ý nghĩa |
|---|---|---|
| `days_since_quarter_end` | (số ngày từ cuối quý trước) / 91; không cắt trên, 30/09 và 31/12 ra 92/91 | Vị trí trong quý |
| `reporting_window` | 1 nếu số ngày đó ≤ 45 | Mùa công bố báo cáo |
| `days_from_tet` | clip((ngày − Tết gần nhất) / 60, −1, 1); cách đều thì lấy Tết sau | Khoảng cách tới Tết |

Ngày Tết trong code: 05/02/2019, 25/01/2020, 12/02/2021, 01/02/2022, 22/01/2023, 10/02/2024, 29/01/2025, 17/02/2026, 06/02/2027. Ngoài ra `finstar_tokens.py` đọc `cal_dow`, `cal_month` là id rời cho embedding.

### 4.10. `tabular_safe` 6 slot

Nguồn: `01_THAY_DOI_DU_LIEU.md`, CTL. `daily_return`, `news_max_deal_value`, `news_max_shares_volume`, `news_yoy_growth_pct`, `news_dividend_pct`, `news_7d_count`. Bản v1 có 8 slot, bỏ `close` (rò tương lai) và `volume` (mức tuyệt đối, trôi theo thời gian).

### 4.11. `ext_*` 15 cột (không dùng ở model cuối)

Nguồn: `NM/26_10_2026_Data_method/README.md`. CTL. Luật thời điểm: số cuối ngày lấy của phiên CafeF gần nhất trước ngày t, cũ tối đa 15 ngày lịch; sự kiện chỉ số chỉ dùng khi `first_usable_date ≤ t`.

| Cột | Ý nghĩa | Có từ |
|---|---|---|
| `ext_prop_net_1d`, `ext_prop_net_5d` | Tự doanh mua ròng / tổng giá trị | 11/2022 |
| `ext_prop_gross_1d` | Tự doanh (mua + bán) / tổng giá trị | 11/2022 |
| `ext_pt_share_1d`, `ext_pt_share_5d` | Phần giá trị thỏa thuận | 2020 |
| `ext_pt_premium_1d` | Giá thỏa thuận bình quân / close − 1, chỉ khi thỏa thuận ≥ 1 tỷ | 2020, khoảng 45% dòng |
| `ext_obi_1d` | (KL đặt mua − KL đặt bán) / tổng, 1 phiên | 2020 |
| `ext_obc_1d`, `ext_obc5` | Chênh số lệnh mua − bán / tổng, 1 và TB 5 phiên | 2020 |
| `ext_size_ratio_1d` | ln(cỡ lệnh mua TB / cỡ lệnh bán TB) | 2020 |
| `ext_room_days` | log(1 + room còn lại / KL khớp TB 20 phiên) | 2020 |
| `ext_idx_add_pending`, `ext_idx_del_pending` | Số chỉ số/ETF đã công bố sẽ thêm/loại mã, chưa tới ngày hiệu lực | 2020 |
| `ext_idx_days_to_eff` | Số ngày lịch tới ngày hiệu lực gần nhất | khoảng 1,5% dòng |
| `ext_idx_recent_eff` | +1 vào / −1 ra trong 14 ngày lịch sau ngày hiệu lực | |

### 4.12. Nhãn (để đối chiếu)

| Tiêu chí | Pipeline OHLCV (`labels.py`) | Nhãn v4 (`NM/01_THAY_DOI_DU_LIEU_V4.md`) |
|---|---|---|
| Giá | `adj_close_pit` | `adj_close_pit`, export sha `d82a1fc4…` |
| Tầm | 5 phiên | 5 phiên theo lịch sàn |
| Định nghĩa | `fwd_ret_5d` = A_{t+5}/A_t − 1; \|x\| < 1e-9 về 0; `y_5d` = fwd > 0; `y_5d_rel` = fwd > trung vị mẫu hợp lệ cùng ngày | 3 lớp theo excess so với trung vị cùng ngày; FLAT nếu \|excess\| < k × σ_riêng × √5 |
| Tham số | không | k = 0,270749 (manifest), σ cửa sổ 60, cắt ±15 điểm %, `excess_scale_train` = 4,336721 |
| Mã hóa | 0/1 | −1 FLAT, 0 DOWN, 1 UP |
| Mask | Mẫu không hợp lệ bị loại | `head1_mask = 0` ở 995 dòng, 78.681 dòng = 1 (ĐKL) |
| Cờ khác | `is_flat` | `limit_lock_t` 3,98% dòng (ĐKL) |

Lý do tách: `is_flat` 2,13% sau khi quy |x| < 1e-9 về 0 (D19). Tham chiếu ~1,3% trong config đo bằng `==` nên nhiễu sai số số thực.

### 4.13. Chuẩn hóa

| Lớp | Công thức | Fit trên | Nguồn |
|---|---|---|---|
| OHLCV `features_z` | Cắt p1/p99 rồi (x − median) / (1,4826·MAD); MAD = 0 thì dùng độ lệch chuẩn dữ liệu đã cắt (D9) | Train chính 55.274 mẫu; mỗi fold có scaler riêng `scaler.json["folds"]` | `out/scaler.json`, ĐKL |
| Macro `macro_X` | Như trên | Các **ngày** duy nhất của train, 1.245 ngày | `scale.py`, ĐKL |
| Token `tech`, `trade`, `macro` | clip((x − center)/scale, ±5); `slog` = sign·log1p\|x\| cho một số cột; nhị phân giữ nguyên; thiếu = 0, mask = 0 | Toàn bộ train 2020–2024 | `token_spec.json`, `build_live_features.py` |
| `mt_*` | "prescaled": robust z (median/IQR); nếu > 5% train bị cắt thì dùng mean/std; clip ±5 | Train | `07_package_v5.py`, ĐKL |

`token_spec.json`: `clip` = 5,0; `built_at` 21/10/2026; `n_samples` 79.676; `dropped_constant_on_train` rỗng.

Giới hạn: scaler token và k fit trên cả train 2020–2024 nên fold 2023/2024 hơi được nhìn trước (`NM/README.md` mục 3 việc 5, CTL). Val, test không ảnh hưởng.

### 4.14. Bộ đặc trưng của model head 1

Nguồn: `MP:New_method_training/Seperate_task/models/*/manifest.json`. ĐKL.

| Bản | Số cột | tech | trade | media | macro | cal | tab | sector |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `MHQc_final` | 79 | 22 | 6 | 18 | 23 | 3 | 6 | 1 |
| `MHQc_live` | 65 | 22 | 6 | 18 | 15 | 3 | 0 | 1 |

`MHQc_live` bỏ `tab_*` và 8 `mt_*` vì không có nguồn sau 23/09 (`build_live_features.py`, chú thích đầu file). `MHQc_live` dùng token `ob_lag1` (sha `d0c512b1…`, ĐKL với manifest). Không dùng `esg`, `bctc`.

---

## 5. Vĩ mô

### 5.1. Hai hệ thống macro, không được gộp

| Tiêu chí | **Macro pipeline** (`finstar/macro`) | **Macro token** (nhóm `macro`, 23 cột) |
|---|---|---|
| Số cột | 16, trong đó 12 dùng | 8 `mt_*` + 12 finstar + 3 `policy_*` |
| Nguồn | SBV, Yahoo, FRED (đối chiếu), vnstock, MOIT, Vietcombank | `mt_*`: `macro_indicators.csv` cũ; 12 cột: `macro_daily`; `policy_*`: 17 dòng `sbv_policy_rate_events` |
| Kiểm PIT | Có đầy đủ (mục 6) | 12 cột: có. `mt_*`: **không**, xem 6.6. `policy_*`: lấy phiên đầu tiên ≥ ngày hiệu lực |
| Đầu ra | `macro_X.npy`, `macro_daily` | `token_features.parquet` |

**Từ 27 xuống 23 cột** (`MP:FinSTAR_data_v2_2026-10-19/01_THAY_DOI_DU_LIEU.md` mục 3, `TM/process_phases/10_danh_gia_data_v2.md`, CTL):
- Bản v1 có 27 cột: 12 cột `mt_*` + 15 cột mới. "15 cột macro mới" khớp `TM/task_board.md` dòng 320.
- Bản v2 bỏ 4 cột mức `mt_brent_oil`, `mt_dxy`, `mt_us10y`, `mt_usdvnd`, còn 8 `mt_*`.
- Lý do: macro giống nhau cho 48 mã trong một ngày, cột mức trôi theo thời gian (`usdvnd` lệch 2,4 độ lệch chuẩn giữa train và val), model dùng nó như "đồng hồ".

| Bộ đặc trưng (MCC, TB 3 seed, CTL) | Chấm 2024 | Chấm val |
|---|---:|---:|
| Không macro | +0,060 | +0,097 |
| Macro, bỏ 4 cột mức | +0,052 | +0,095 |
| Macro đủ | +0,045 | +0,063 |
| Chỉ 4 cột mức + mã cổ phiếu | +0,014 (train 0,39) | +0,031 (train 0,37) |

Cách mô tả ở `10_danh_gia_data_v2.md` khác nhẹ: "bỏ 12 cột `macro_tabular_*` (có 4 cột mức), thêm 8 cột dạng thay đổi". Hai cách đều ra 23.

**Danh sách 23 cột macro token** (ĐKL, `token_spec.json`):

| Nhóm | Cột | Công thức | Nguồn |
|---|---|---|---|
| `mt_*` (8) | `mt_brent_ret5`, `mt_brent_ret20` | % đổi 5, 20 dòng của `brent_oil` | `04_package_and_audit.py` |
| | `mt_dxy_ret5` | % đổi 5 dòng của `dxy` | như trên |
| | `mt_us10y_diff5` | Hiệu 5 dòng của `us10y` | như trên |
| | `mt_vcb_ret5` | % đổi 5 dòng của `usdvnd` | như trên; `usdvnd` trùng Yahoo `VND=X` 100%, không phải tỷ giá Vietcombank dù tên có `vcb` (ĐKL) |
| | `mt_mkt_ret5` | Tổng 5 ngày của trung vị % đổi ngày 48 mã | như trên |
| | `mt_mkt_vol20` | Độ lệch chuẩn 20 ngày của cùng chuỗi, `min_periods=1`, thiếu thì 0 | như trên |
| | `mt_macro_stress_index` | (\|dxy_ret5\| + \|brent_ret5\| + 2·\|vcb_ret5\|) / 4 | như trên |
| Finstar (12) | `usd_ret5`, `usd_ret20`, `usd_vol20`, `brent_ret5`, `brent_ret20`, `brent_vol20`, `spx_ret1`, `spx_ret5`, `vni_ret5`, `vni_ret20`, `vni_vol20`, `vni_dd252` | Xem 5.5 | `macro_daily` |
| Lãi suất (3) | `policy_refi_rate` | Lãi suất tái cấp vốn | `sbv_policy_rate_events` |
| | `policy_last_change_pp`, `policy_recent_change` | **Chưa tìm thấy công thức**, xem mục 10 | như trên |

Tham số token cột finstar (center / scale): `usd_ret5` 0,00032 / 0,00874; `usd_ret20` 0,00172 / 0,02041; `usd_vol20` 0,00375 / 0,00117; `brent_ret5` 0,00422 / 0,04391; `brent_ret20` 0,00959 / 0,09260; `brent_vol20` 0,02087 / 0,01490; `spx_ret1` 0,00101 / 0,00906; `spx_ret5` 0,00498 / 0,01940; `vni_ret5` 0,00578 / 0,02353; `vni_ret20` 0,01146 / 0,04928; `vni_vol20` 0,01034 / 0,00510; `vni_dd252` −0,07292 / 0,10996; `policy_refi_rate` 4,5 / 0,37064; `policy_last_change_pp` −0,5 / 0,47536.

### 5.2. Danh sách chuỗi

Cột [MP] ĐKL, đọc `macro_series.csv`. Tổng 14 chuỗi cộng đúng 22.926 dòng. Độ trễ = `avail_date − obs_date` đo thật (ngày dương lịch).

| Chuỗi | Nguồn | Tần suất | Độ trễ (trung vị / lớn nhất) | n [TL] | n [MP] | Khoảng [MP] | Vai trò |
|---|---|---:|---|---:|---:|---|---|
| `usdvnd_sbv` | SBV API, content-structure 137473 | Ngày làm việc | 0 / 23 | 1.565 | 1.584 | 01/12/2018 → 30/10/2026 | Tỷ giá trung tâm |
| `dxy` | Yahoo `DX-Y.NYB` | Ngày Mỹ | 1 / 1 | 1.971 | 1.990 | 03/12/2018 → 30/10/2026 | Chính |
| `brent` | Yahoo `BZ=F` | Ngày | 1 / 1 | 1.972 | 1.991 | 03/12/2018 → 30/10/2026 | Chính |
| `brent_clean` | Tích lũy lợi suất `BZ=F` | Ngày | 1 / 1 | không ghi | 1.991 | như trên | Chỉ số, không phải giá |
| `spx` | Yahoo `^GSPC` | Ngày Mỹ | 1 / 1 | 1.969 | 1.987 | 03/12/2018 → 29/10/2026 | Chính |
| `vnindex` | vnstock (VCI) | Phiên VN | 0 / 0 | 1.954 | 1.973 | 03/12/2018 → 30/10/2026 | Chính |
| `e5ron92_retail` | MOIT, thông báo gốc | Kỳ điều hành | 1 / 1 | 159 | 161 | 04/01/2018 → 29/10/2026 | Một nguồn |
| `do005s_retail` | MOIT, thông báo gốc | Kỳ điều hành | 1 / 1 | 206 | 208 | 22/11/2014 → 29/10/2026 | Không làm đặc trưng |
| `usdvnd_vcb_sell` | Vietcombank `/api/exchangerates` | Ngày | 1 / 1 | 1.495 | 1.513 | 03/02/2020 → 29/10/2026 | Đối chiếu |
| `usdvnd_vcb_transfer` | như trên | Ngày | 1 / 1 | không ghi | 1.513 | như trên | Đối chiếu |
| `ref_fred_DTWEXBGS` | FRED | Ngày | 1 / 1 | không ghi | 1.970 | 03/12/2018 → 23/10/2026 | Đối chiếu DXY |
| `ref_fred_DCOILBRENTEU` | FRED | Ngày | 14 / 14 | không ghi | 2.000 | 03/12/2018 → 27/10/2026 | Đối chiếu Brent |
| `ref_fred_SP500` | FRED | Ngày | 1 / 1 | không ghi | 1.986 | 03/12/2018 → 28/10/2026 | Đối chiếu S&P |
| `ref_yahoo_VND=X` | Yahoo | Ngày | 1 / 1 | không ghi | 2.059 | 03/12/2018 → 30/10/2026 | Chỉ kiểm độ hợp lý |

Kỳ điều hành xăng: chu kỳ 10 ngày trước 23/11/2023; từ 23/11/2023 cố định thứ Năm hằng tuần theo Nghị định 80/2023 (`sources/moit_fill.py`, ĐKL với docstring).

Nhóm mở rộng VIX, UST10Y đã cài nhưng **tắt** (`extended.enabled: false`). `fx_prem`, `ib_on`, `cpi_yoy` chưa làm vì thiếu nguồn kiểm chứng (D49).

Luật thu thập ([MP] config, ĐKL): nguồn nhà nước và ngân hàng dùng UA tự khai báo `FinSTAR-research/1.0`, 1 yêu cầu/10 giây, tối đa 200 yêu cầu/lần (MOIT, VCB 250), cooldown 6 giờ, dừng ngay khi 403/429. FRED, Yahoo giữ UA mặc định.

### 5.3. Quy tắc thời điểm và ngưỡng tuổi

Nguồn: `pipeline_macro/clean.py`, `asof.py`, `config.yaml`, `DECISIONS.md` D3, D6, D33. ĐKL.

| Nhóm | `avail_date` | Ý nghĩa | Ngưỡng tuổi |
|---|---|---|---|
| fx | d; đăng sau 09:00 thì ngày sau ngày đăng | `d ≤ t` | 10 ngày |
| usd, brent, spx | d + 1 | `d < t` | 10 ngày |
| vni | d | `d ≤ t`, chỉ dùng khi đúng ngày | 0 |
| petrol | kỳ + 1 | `period < t`, thông báo đăng ~14:36–15:00 | 45 ngày |
| VCB | d + 1 | `UpdatedDate` 23:00 của chính ngày | Không vào đặc trưng |
| FRED Brent | d + 14 | Cận an toàn, **chưa xác minh** lịch EIA | Không vào đặc trưng |
| vix, us10y | d + 1 | Đang tắt | 10 ngày |

Phiên t dùng quan sát có `obs_date` lớn nhất trong các dòng `avail_date ≤ t`. Quá tuổi thì giá trị thành NaN, `m_<nhóm>` = 1. `age_days` âm thì dừng lỗi.

Đo thật [MP], `dq_report_macro.md`:

| Nhóm | Phiên bị mask | % mask | Tuổi lớn nhất mọi phiên | Tuổi lớn nhất không mask | Tuổi trung vị |
|---|---:|---:|---:|---:|---:|
| fx | 110 | 6,46 | 143 | 10 | 0 |
| usd | 0 | 0 | 4 | 4 | 1 |
| brent | 0 | 0 | 4 | 4 | 1 |
| petrol | 324 | 19,03 | 303 | 45 | 7 |
| spx | 0 | 0 | 4 | 4 | 1 |
| vni | 0 | 0 | 0 | 0 | 0 |

### 5.4. Xử lý từng nguồn

**SBV.**
- Gộp theo (`SoVanBan`, `NgayBanHanh`), giữ ngày áp dụng sớm nhất, bỏ bản ghi cuối tuần lặp thông báo thứ Sáu.
- [TL]: bỏ 320, còn 1.565; 333 dấu thời gian thật, 325 trước 09:00. [MP]: tải 1.907, bỏ 323, còn 1.584; 352 dấu thời gian thật, 344 trước 09:00, sớm nhất 07:32. Cả hai: 8 bản đăng muộn.
- Bản ghi trước 2025 có `datePublished` = 00:00Z, không có giờ thật; giả định công bố buổi sáng như các bản có dấu thời gian (`source_audit.md`).
- Lỗ hổng: thiếu ~1 tuần cuối mỗi tháng 2019–2024, thiếu hẳn 25/12/2024 → 10/06/2025 (chỉ có 1 bản ghi thứ Bảy 26/04/2025 đăng bù).
- Mốc 403: [TL] 07/10/2026 07:35:35Z; `DECISIONS.md` và `source_audit.md` [MP] ghi 17/10/2026 08:26:21Z. Xem mục 9.

Khoảng cách giữa hai thông báo liên tiếp [MP], ĐKL: 1 ngày 1.180 lần; 2–3 ngày 307; 4 ngày 19; 5–6 ngày 16; 7–9 ngày 43; 10–14 ngày 16; 15–30 ngày 0; trên 30 ngày 2.

**Brent.** Hai trạng thái, liệt kê cả hai:

| Mốc | Quy tắc | Ngày bị thay | Ngày `spot_futures_gap` | Nguồn |
|---|---|---:|---:|---|
| Vòng 1 [TL] | Thay mọi ngày chênh > 0,05 | 27 | | Phase 5 |
| Vòng 2 [TL] | Thay khi chênh > 0,05 và là ứng viên đổi hợp đồng | 9 | 18 | Phase 5 |
| `DECISIONS.md` D8 và `source_audit.md` [MP] | Như vòng 2, chữ trong báo cáo | 30 → 10 | 20 | Báo cáo tự sinh |
| **Code hiện tại [MP]** | `brent_fred_replace: false`: chỉ gắn cờ, giữ Yahoo | **0** | 20 | `config.yaml`, `clean.py`; `macro_series.csv`: `roll_suspect_kept_yahoo` 10, `spot_futures_gap` 20 (ĐKL) |

Comment trong `clean.py`: thay bằng FRED làm chuỗi phụ thuộc lịch công bố FRED chưa xác minh, gây rò rỉ PIT. Bảng trong `source_audit.md` vẫn in chữ "THAY", đây là chữ cũ của báo cáo, không khớp cờ dữ liệu. `brent_clean` là chỉ số tích lũy, phiên cuối 81,24 so với Yahoo 100,32 [TL], chỉ dùng tính lợi suất.

**Giá xăng MOIT.** Đọc bằng regex từ thân bài. `petrol_chg_last` lấy P_prev = P − mức thay đổi ghi trong thông báo, thiếu thì kỳ liền trước. Trang đọc [TL] 891, [MP] 903; có giá E5 169 và 171; lỗi đọc 674 và 684. Kỳ còn thiếu [TL] 63 (48 kỳ không có trang), [MP] 65 (50 kỳ không có trang). `verified = 1` theo từng dòng vì đọc từ thông báo gốc, nhưng `trust = unverified` vì chỉ một nguồn.

**Vietcombank.** Tiêu chí ở Phase 6. Bảng so sánh ở 5.6. `UpdatedDate` [MP]: 23:00 ở 1.511 bản, 17:05 và 13:49 mỗi giờ 1 bản.

**Lãi suất điều hành: hai bản.**

| Bản | Số dòng | Khoảng | Nguồn |
|---|---:|---|---|
| `policy_rate_refi` của pipeline | 1 quyết định | Từ 19/06/2023, trước đó NaN | Cổng SBV, content-structure 3450482 |
| `sbv_policy_rate_events` | 17 dòng, 10 quyết định | 16/09/2019 → 19/06/2023 | `MP:Data_Folder/Data_GroundTruth/scripts/ref_sbv_policy_rates.py`: **nguồn thứ cấp** (trang luật, báo), chưa đối chiếu văn bản gốc trong phiên này |

| Quyết định | Hiệu lực | Tái cấp vốn | Tái chiết khấu |
|---|---|---|---|
| 1870/QĐ-NHNN | 16/09/2019 | mốc 6,0 | mốc 4,0 |
| 418/QĐ-NHNN | 17/03/2020 | 6,0 → 5,0 | 4,0 → 3,5 |
| 918/QĐ-NHNN | 13/05/2020 | 5,0 → 4,5 | 3,5 → 3,0 |
| 1728/QĐ-NHNN | 01/10/2020 | 4,5 → 4,0 | 3,0 → 2,5 |
| 1606/QĐ-NHNN | 23/09/2022 | 4,0 → 5,0 | 2,5 → 3,5 |
| 1809/QĐ-NHNN | 25/10/2022 | 5,0 → 6,0 | 3,5 → 4,5 |
| 313/QĐ-NHNN | 15/03/2023 | không đổi | 4,5 → 3,5 |
| 574/QĐ-NHNN | 03/04/2023 | 6,0 → 5,5 | không đổi |
| 950/QĐ-NHNN | 25/05/2023 | 5,5 → 5,0 | không đổi |
| 1123/QĐ-NHNN | 19/06/2023 | 5,0 → 4,5 | 3,5 → 3,0 |

Đếm dòng: tái cấp vốn 9, tái chiết khấu 8, tổng 17, khớp `token_spec.json` (ĐKL).

### 5.5. 16 đặc trưng của macro pipeline

Nguồn: `DATA_DICTIONARY_MACRO.md`, `pipeline_macro/features.py`. ĐKL. Mỗi đặc trưng tính trên lịch quan sát của chính chuỗi rồi as-of join vào lịch phiên VN.

| Đặc trưng | Công thức | Cửa sổ | Ý nghĩa | Dùng? |
|---|---|---|---|---|
| `fx_ret5` | ln(F_d / F_{d−5}), d−5 = phiên VN thứ 5 trước d, tra đúng ngày | 5 | VND mất giá ngắn hạn | Không |
| `fx_ret20` | ln(F_d / F_{d−20}), như trên | 20 | Xu hướng tỷ giá ~1 tháng | Không |
| `usd_ret5` | ln(D_d / D_{d−5}) | 5 | USD mạnh lên toàn cầu | Có |
| `usd_ret20` | ln(D_d / D_{d−20}) | 20 | Xu hướng USD | Có |
| `usd_vol20` | std 20 quan sát của ln(D_d/D_{d−1}) | 20 | Bất ổn tiền tệ | Có |
| `brent_ret5` | ln(B_d / B_{d−5}) | 5 | Cú sốc năng lượng | Có |
| `brent_ret20` | ln(B_d / B_{d−20}) | 20 | Xu hướng dầu | Có |
| `brent_vol20` | std 20 quan sát của ln(B_d/B_{d−1}) | 20 | Bất ổn thị trường dầu | Có |
| `petrol_chg_last` | ln(P_a / P_prev) của kỳ mới nhất; giữ giá → 0 | 1 kỳ | Thay đổi giá xăng nội địa | Không |
| `petrol_age` | Số ngày từ kỳ gần nhất đến t | | Độ mới | Không |
| `spx_ret1` | ln(S_d / S_{d−1}) | 1 | Động lượng và trạng thái rủi ro toàn cầu đến ngày Mỹ t−1 | Có |
| `spx_ret5` | ln(S_d / S_{d−5}) | 5 | Như trên, ~1 tuần | Có |
| `vni_ret5` | ln(I_t / I_{t−5}) | 5 | Động lượng thị trường VN | Có |
| `vni_ret20` | ln(I_t / I_{t−20}) | 20 | ~1 tháng | Có |
| `vni_vol20` | std 20 phiên của ln(I_t/I_{t−1}) | 20 | Biến động thị trường | Có |
| `vni_dd252` | I_t / max(I, 252 phiên, tối thiểu 200) − 1 | 252 | Sụt từ đỉnh 1 năm, ≤ 0 | Có |

- `use_in_model`: 12/16; `age_mask_inputs` đều `false`; nhóm E (`impact5_*`) `false`.
- Nhóm E: `macro_impact_X.npy` [N, 12] = `expo0`, `expo5`, `impact5` × 4 driver (fx, usd, brent, spx). Mặc định không dùng.
- Lớp giải thích `macro_explain.parquet`: `fx_level`, `usd_level`, `brent_level`, `spx_level`, `vni_level`, `e5ron92_price`, `do005s_price`, `policy_rate_refi`, `policy_last_change_date`, mỗi cột kèm tuổi.
- Ngữ cảnh chữ `macro_context_text.parquet`: một câu mỗi phiên từ 12 đặc trưng ready, không có fx, xăng, không có từ nhân quả. Ví dụ [MP]: "DXY 5 phiên: +0,4%; DXY 20 phiên: −0,1%; biến động ngày DXY (20 quan sát): 0,27%; Brent 5 phiên: +1,5%; Brent 20 phiên: +12,3%; …; VN-Index cách đỉnh 252 phiên: −9,7%."

### 5.6. Độ phủ, đối chiếu, trạng thái

| Chỉ tiêu | [TL] CTL | [MP] ĐKL |
|---|---|---|
| SBV phủ đúng ngày từ 02/01/2020 (ngưỡng 98%) | 75,65% | 75,92% |
| `fx_ret5` / `fx_ret20` (ngưỡng 95%) | 75,65% / 74,29% | 75,92% / 74,57% |
| `fx_ret20` theo quan sát SBV (tham khảo) | không ghi | 93,54% |
| `petrol_chg_last` | 80,76% | 80,97% |
| DXY vs FRED, tương quan lợi suất ngày | 0,7664 | 0,7664 (n 1.961); mức 0,8888 |
| Brent vs FRED | 0,8289 | 0,8219 (n 1.954) |
| S&P vs FRED, lệch lớn nhất | 0,1189% | 0,1189%, 1 ngày (11/08/2021: Yahoo 4442,41, FRED 4447,70) |
| VN-Index vs EW48 | 0,9540 (1.683 phiên) | 0,9531 (1.702 phiên) |
| VCB vs SBV, tương quan return ngày giá bán | 0,1880 (961 cặp) | 0,1859 (979 cặp) |
| VCB phủ đúng ngày | 88,78% | 88,84% |
| VCB ngày hỏi / có số / rỗng | 1.733 / 1.495 / 238 | 1.751 / 1.513 / 238 |
| VCB chuỗi không đổi dài nhất | 16 phiên | 16 phiên |
| Lịch sử VCB | ~6,67 năm | ≈ 6,74 năm |

Độ phủ theo năm (%):

| Chỉ tiêu | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | Nguồn |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| SBV đúng ngày | 77,38 | 74,00 | 75,10 | 75,10 | 76,80 | 57,43 | 100 | [TL] và [MP] trùng |
| `m_fx` = 0 | 100 | 100 | 100 | 97,59 | 99,60 | 58,63 | 100 | [MP] |
| `fx_ret5` | 78,57 | 75,20 | 75,90 | 73,49 | 76,40 | 56,22 | 100 | [MP] |
| `fx_ret20` | 78,57 | 74,80 | 77,11 | 75,50 | 71,20 | 49,40 | 100 | [MP] |
| Giá xăng | 77,78 | 18,00 | 85,94 | 91,97 | 100 | 98,39 | 97,84 | [TL] |
| Giá xăng | 77,78 | 18,00 | 85,94 | 91,97 | 100 | 98,39 | 98,04 | [MP] |

Số kỳ xăng theo năm [MP]: 8, 2, 20, 24, 32, 41, 26; khoảng trống dài nhất 89, 303, 101, 76, 35, 49, 49 ngày. 12 đặc trưng dùng: 100% mọi năm. Phase 9: trên mẫu, `fx_ret5` thiếu 24,9%, `fx_ret20` 26,6%, xăng 18,1%, 12 đặc trưng dùng 0%.

Trạng thái (`feature_status.json`, D46): `ready` nếu ≥ 95% phiên từ 02/01/2020 có giá trị; `degraded` nếu 0 < phủ < 95%; `blocked` nếu 0. `trust = verified` chỉ khi có nguồn độc lập cùng đại lượng khớp trong dung sai, hiện chỉ S&P 500 với FRED SP500. fx: `degraded`, `unverified`. Xăng: `degraded`, `single_source`.

Số tham chiếu ([MP] `acceptance_report.md` mục 6): SBV 12/06/2026 = 25.155 Đạt; SBV 03/02–12/06/2026 trong [25.038; 25.155], n = 86, Đạt; Brent 21/04/2020 = 19,33 Đạt; DXY 2020–2025 trong [89,44; 114,11] Đạt; số phiên VN-Index = OHLCV Đạt; E5RON92 21/01/2022–17/09/2026: 139 kỳ, [18.283; 31.302] so tài liệu bên thứ ba 117 kỳ, [18.233; 31.302]: **Không đạt**, không sửa số cho khớp.

### 5.7. Sự kiện vĩ mô

**Bảng `macro_events`** ([MP] ĐKL):

| type | name | Số dòng | Từ | Đến |
|---|---|---:|---|---|
| `fuel_price` | Giá bán lẻ dầu DO 0,05S | 208 | 22/11/2014 | 29/10/2026 |
| `fuel_price` | Giá bán lẻ xăng E5RON92 | 161 | 04/01/2018 | 29/10/2026 |
| `policy_rate` | Lãi suất tái cấp vốn | 1 | 19/06/2023 | 19/06/2023 |
| `policy_rate` | Lãi suất tái chiết khấu | 1 | 19/06/2023 | 19/06/2023 |

Tổng 371 [MP]; 367 [TL]. Cột: `event_date`, `type`, `name`, `value`, `prev_value`, `change_pct`, `source`, `source_url`, `effective_session`. Sự kiện trước 2020 mang `effective_session` = 02/01/2020, phiên đầu lịch, nên khi dùng phải lọc theo `event_date`.

**Cú sốc cho module ngành** (`sector/events.py`, `shocks.py`, ĐKL):
- 5 driver: fx, usd, brent, spx, petrol.
- x1(t), x5(t) = ln(L_{d(t)} / L_{d(t−1)}), ln(L_{d(t)} / L_{d(t−5)}) trên lịch phiên VN, as-of theo `avail_date`.
- Sự kiện lớn: |x5(t)| ≥ Q90 của |x5| trên các phiên ≤ t−1, tối thiểu 250 quan sát. Xăng: mỗi kỳ có thay đổi ≠ 0.
- Gộp đợt: cùng driver, cùng hướng, cách nhau ≤ 5 phiên.
- Trạng thái thị trường: trend (VN-Index so MA200), vol (so trung vị mở rộng đến t−1), dd (`vni_dd252` ≤ −10%).
- Mỗi ô: `n_episodes`, `mean`, `baseline`, `lift`, CI95 bootstrap 2.000 lần theo đợt, p thô, `q_fdr`. Ẩn ô khi n < 8 (all) hoặc < 5 (trạng thái). strong: q < 0,10 và CI không chứa 0; weak: p < 0,05.

Số đợt theo driver và năm [MP], ĐKL:

| driver | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|
| brent | 12 | 6 | 11 | 4 | 2 | 6 | 14 |
| fx | 7 | 17 | 14 | 8 | 9 | 5 | 2 |
| petrol | 9 | 2 | 19 | 19 | 20 | 29 | 17 |
| spx | 14 | 6 | 21 | 4 | 5 | 8 | 3 |
| usd | 17 | 5 | 18 | 12 | 6 | 11 | 9 |

### 5.8. Đo giá trị của macro

Mô hình đo: `HistGradientBoostingClassifier` (max_depth 3, learning_rate 0,05, max_iter 150, min_samples_leaf 200, l2 5,0, seed 0). Chỉ là phép đo, không phải mô hình cuối. Mọi biến thể trên cùng tập dòng. Bootstrap khối tháng ghép cặp 500 lần. Placebo 50 lần mỗi fold.

**[TL], `00_BAO_CAO...` mục 7, nguồn gốc `round4_calendar_check.json`, CTL (file này không còn trên minipc).** (b) = 21 OHLCV; (c0) = (b) + 12 macro sạch; (c1) = (b) + 16 macro.

| Fold | AUC (b) | AUC (c0) | Δ c0 | CI95 Δ c0 | Phân vị placebo | AUC (c1) | Δ c1 |
|---|---:|---:|---:|---|---|---:|---:|
| 2023 | 0,4934 | 0,4986 | +0,0052 | [−0,0366; +0,0372] | 44 | 0,5685 | +0,0751 |
| 2024 | 0,4989 | 0,5539 | +0,0550 | [−0,0072; +0,1106] | 100 | 0,4964 | −0,0025 |
| 2025 | 0,5215 | 0,5267 | +0,0053 | [−0,0725; +0,0991] | 78 | 0,5101 | −0,0114 |
| 2026 | 0,5405 | 0,5861 | +0,0456 | [−0,0430; +0,1050] | 100 | 0,5810 | +0,0405 |

**[MP], `out_macro/acceptance_report.md` mục 8b', ĐKL.** (c) = 21 + 16 macro; (c') = 21 + 12 macro `use_in_model`.

| Fold | Dòng test | AUC (b) | AUC (c) | Δ (c−b) | CI95 | AUC (c') | Δ (c'−b) | CI95 |
|---|---:|---:|---:|---:|---|---:|---:|---|
| 2023 | 10.464 | 0,4934 | 0,5728 | +0,0794 | [0,0227; 0,1316] | 0,4924 | −0,0010 | [−0,0408; 0,0322] |
| 2024 | 11.643 | 0,4989 | 0,4982 | −0,0007 | [−0,0708; 0,0694] | 0,5626 | +0,0637 | [−0,0053; 0,1234] |
| 2025 | 6.627 | 0,5215 | 0,5158 | −0,0057 | [−0,0888; 0,1045] | 0,5258 | +0,0044 | [−0,0804; 0,0982] |
| 2026 | 9.165 | 0,5393 | 0,5810 | +0,0418 | [−0,0305; 0,1024] | 0,5890 | +0,0497 | [−0,0237; 0,1078] |
| TB | | 0,5132 | 0,5419 | +0,0287 | 1/4 fold CI loại 0 | 0,5424 | | |

Hai bảng trùng ở AUC (b) ba fold đầu nhưng lệch ở (c0)/(c') và (c1)/(c), vì dữ liệu thêm phiên và mô hình fit lại. **Kết luận không đổi ở cả hai ảnh chụp:** chưa chứng minh được macro giúp dự báo. Riêng [TL] viết: "chưa chứng minh được, chưa phải vô ích".

Các phép đo khác [MP]:
- Spearman chuỗi thời gian đặc trưng tại t với tổng `r_mkt` 5 phiên tới: 3/16 có CI loại 0 (`usd_ret5` −0,1548; `spx_ret1` +0,1216; `spx_ret5` +0,1084), kỳ vọng 0,8 do ngẫu nhiên, không hiệu chỉnh đa phép thử.
- Phân vị của AUC thật trong placebo (mô hình chỉ macro): 96, 38, 54, 98. Placebo trung bình 0,4999 (Đạt).
- Phân vị của (c) trong placebo: 100, 40, 50, 100.
- Kiểm bộ đánh giá: điểm ngẫu nhiên AUC gộp 0,5001; điểm hằng số AUC 0,5, MCC 0; điểm bằng nhãn AUC 1: Đạt.
- Hiệu ứng qua đêm, **chỉ báo cáo, cấm dùng**: Spearman giữa S&P ngày Mỹ d và VN-Index phiên VN kế tiếp = 0,2070 (CI95 0,1574–0,2507, n 1.697) [TL]; 0,2081 (0,1576–0,2513, n 1.716) [MP]. Bản lùi đúng `spx_ret1` với `r_mkt` 0,1651 (n 1.702).

Mô hình cơ sở OHLCV, 21 đặc trưng:

| Chỉ tiêu | [TL] CTL | [MP] ĐKL |
|---|---|---|
| AUC 2023 / 2024 / 2025 / 2026 | 0,5070 / 0,5175 / 0,5115 / 0,5275 | 0,5070 / 0,5175 / 0,5115 / 0,5276 |
| AUC trung bình | 0,5159 Đạt | 0,5159 Đạt |
| MCC lớn nhất (kỳ vọng < 0,03) | +0,0405 Không đạt | +0,0396 Không đạt |
| IC `obi5` (tham chiếu 0,050 ± 0,005) | +0,0552, lệch +0,0052, LỆCH | +0,0537, lệch +0,0037, ĐẠT |

Fold walk-forward [MP]: train/test 30.959/11.712; 42.959/11.691; 54.898/11.468; 66.601/9.353; tỷ lệ tăng test 0,534 / 0,494 / 0,539 / 0,435.

### 5.9. Phản ứng ngành

| Chỉ tiêu | [TL] CTL | [MP] ĐKL |
|---|---|---|
| Ô p < 0,05 / tổng ô | 89/1.888 (4,7%) | 88/1.888 (0,047) |
| Placebo TB / p95 | 4,6% / 6,1% | 0,046 / 0,066 |
| Số bảng as_of / lượt đợt | 81 / 15.059 | 82 / 15.429 |
| Cùng dấu F5 sau 12 tháng | 0,580 [0,550; 0,609] | 0,587 [0,557; 0,617], 1.095 ô |
| Cùng dấu `beta5f` | 0,549 [0,521; 0,577] | 0,550 [0,521; 0,578], 1.212 ô |
| Thẻ | 51 thẻ, 76 dữ kiện weak, 0 strong | 51 thẻ, 76 dữ kiện weak, 0 strong |

`macro_sector_report.md` câu đầu: "Không có bằng chứng thống kê rằng các phản ứng ngành tách khỏi nhiễu". Một dòng con vượt p95 ở [MP]: chế độ `trend=up` 0,0906 so với p95 0,0781. Đây là 1 trong 14 dòng của bảng con, cần đọc như nhiễu đa phép thử chứ không phải phát hiện. Khoảng tin cậy cùng dấu là cận lạc quan vì các ô tương quan.

---

## 6. Kiểm chống rò rỉ, point-in-time, kiểm chứng

### 6.1. Giả định 14:45

- Quy tắc dự án: chỉ dùng dữ liệu có trước 14:45 của phiên t (`CLAUDE.md`, `Project_proposal.md`). `phase2.session_cutoff: "14:45"`.
- `map_to_session` (D21): công bố đúng hoặc trước 14:45 thuộc phiên đó; sau 14:45 hoặc ngày nghỉ thuộc phiên kế tiếp; thời điểm không múi giờ hiểu là giờ VN; chỉ có ngày thì coi 00:00; vượt lịch trả NaT.
- Giá đóng cửa t được **coi là biết lúc 14:45** (`NM/Seperate_task/task.md` dòng 94, `DATA_DICTIONARY_MACRO.md`). Đây là giả định, phiên này không thấy phép đo bằng dấu thời gian. Nến 1 phút DNSE từ 27/07/2026 có thể dùng để kiểm sau này.
- Thực tế thu thập: dữ liệu ngày tải lúc 18:00, `session_cutoff_hour: 17`. Theo `Project_proposal.md` mục 8, head 1 live chạy 21:00. Vì vậy live chạy muộn hơn 14:45, không sớm hơn.

### 6.2. OHLCV

| Phép kiểm | Cách làm | Kết quả [TL] |
|---|---|---|
| Cắt cụt (`pipeline/leak.py`, `tests/test_leak.py`) | 200 mẫu, seed 20240101; cắt đầu vào tại ngày t, tính lại 21 đặc trưng, 4 mặt nạ, 12 cột giải trình, cửa sổ; dung sai 1e-9 | 0 sai lệch |
| Kiểm công thức tay | 3 ca, vòng lặp Python thuần | Đạt |
| Nhãn | `test_label_definition` | Đạt; Phase 9 tính lại 0/75.672 lệch |
| Mẫu không chạm no_trade | `test_no_trade_never_touched` | Đạt |
| Biên chia tập, walk-forward | `test_split_boundaries`, `test_walk_forward` | Đạt |
| Ngưỡng nghi rò rỉ | AUC > 0,6 | Không chạm |
| Chạy lần 2 so SHA-256 | `pipeline.acceptance` mỗi ngày | [TL] Đạt, [MP] ĐẠT (ĐKL) |

Giới hạn phạm vi của test cắt cụt: test đọc CSV đã hợp nhất, nên **không phủ bước `reconcile.py`**. Đọc code thấy hai chỗ dùng thông tin sau t ở bước hợp nhất (suy luận từ code, chưa đo):
1. Chọn nguồn OHLC khi hai nguồn lệch: ưu tiên nguồn có close bằng `ref` của **phiên sau**. `flag_px_disagree` có 1.375 dòng, đều ở 2020–2021, 0 dòng từ 2022 (ĐKL).
2. `band_pct` dùng `.ffill().bfill()`, nên ô thiếu có thể lấy từ dòng sau.

### 6.3. Macro

Nguồn: `MP:finstar/macro/out_macro/acceptance_report.md`, `pipeline_macro/checks.py`. ĐKL với số trong báo cáo.

| Phép kiểm | Cách làm | [TL] | [MP] |
|---|---|---|---|
| Cắt cụt | 200 phiên, seed 20260101, dung sai 1e-9 | 0 sai lệch | 5.600 giá trị so sánh, 5.436 khác NaN, 0 lệch |
| Nhiễu đối kháng | Nhân quan sát có ngày khả dụng sau t với số ngẫu nhiên [1e3; 1e6] | 0 đổi | 0 đổi |
| Căn lịch | Kiểm từng nhóm | 0 vi phạm | 0 vi phạm, 0 tuổi âm, 1.703 phiên mỗi nhóm |
| Cắt cụt trên `macro_X` | 200 mẫu, tính lại 16 đặc trưng | 0 lệch | 0 lệch |
| Ghép theo dòng | 76.565 × 16 ô | 0 lệch | 0 ô lệch; 66.354 ô NaN, 0 ô NaN mà mask = 0 |
| Scaler | Chỉ ngày train | 1.245 ngày | 02/01/2020 → 24/12/2024, 1.245 ngày |
| Bộ phản ứng ngành, cắt cụt | 20 as_of, 53.504 dòng | 0 lệch (số khác) | 0 lệch |
| Cửa sổ đã khép | t*+5 ≤ as_of | 81 bảng, 15.059 đợt | 82 bảng, 15.429 đợt, 33.896 ô `beta5f` |
| Đối chiếu độc lập | 12 ô so statsmodels, 12 ô so cài đặt thứ hai | 2,89e-15 / 9,99e-16 | 7,11e-15 / 5,55e-16 |
| Thẻ bằng chứng | Từ nhân quả, truy nguồn, as_of | Đạt | 0 từ nhân quả, 0 không truy được, 0 as_of sau ngày thẻ |
| **Rò rỉ qua mặt nạ** | Mô hình chỉ dùng `m_*` và `*_age_days` | **Không đạt** (fold 2023 AUC 0,539) | **Không đạt**: 0,5390 / 0,5261 / 0,5077 / 0,5257, TB 0,5246; yêu cầu mỗi fold 0,5 ± 0,02 |

Vì sao mặt nạ không đạt: `*_age_days` mã hóa lịch (chuỗi Mỹ tuổi 3 vào thứ Hai; tuổi SBV lớn cuối tháng). Cột lệch nhiều nhất: `fx_age_days` fold 2023; `petrol_age_days` các fold còn lại. Xử lý: age và mask của mọi nhóm **không** vào mô hình (`macro_use_in_model.json`).

`pipeline_macro.run` thoát mã 1 nếu kiểm PIT thất bại, nên `daily.py` không xuất DB từ lần chạy đó (comment trong `run.py`, ĐKL với dòng 453).

Số yêu cầu tới `vietdataverse.online`: 0 (R3-6).

### 6.4. Sổ lệnh và khối ngoại: câu hỏi Q1

Vấn đề: `obi5`, `szr5` và các số khối ngoại là bản chốt cuối ngày, lúc 14:45 chưa công bố.

| Tiêu chí | Bản gốc | `no_ob` | `ob_lag1` |
|---|---|---|---|
| 8 cột liên quan | Số cùng ngày t | Bỏ hẳn | Lấy số phiên t−1 |
| Dùng ở model cuối | Không | Không | **Có**, sha `d0c512b1…` (ĐKL với 2 manifest) |

8 cột: `obi5`, `szr5`, `fnet5`, `fown`, `fown_chg20`, `m_foreign`, `foreign_net_share`, `foreign_gross_share`. Script `TM/data_v4/lag_ob_v4.py`; 55 dòng không có phiên liền trước (`lag_manifest.json`, ĐKL). `hit_up5`, `hit_dn5` không lùi vì giá đóng cửa coi là có lúc 14:45.

Hai cách nhìn trong tài liệu, liệt kê cả hai:
- `01_THAY_DOI_DU_LIEU.md` (v2): `szr5` "không phải rò", vì là trung bình trượt kết thúc ở t và thời điểm dự báo 14:45 sau đóng cửa.
- `task.md`, `14_de_xuat_nhan_v4.md`: các số này chưa công bố lúc 14:45, không dùng bản cùng ngày.

Bằng chứng ủng hộ cách thứ hai: thống kê đặt lệnh của SSI còn bị sửa sau ngày giao dịch (mục 3.6). Kiểm độ lùi (README 26/10, CTL): `obi5` tự tính từ `ext_obi_1d` khớp `obi5` bản `ob_lag1`, Spearman 0,99 trên 79.102 dòng; lệch 1 phiên chỉ còn 0,89.

### 6.5. Chia tập: hai quy tắc

| Tiêu chí | Pipeline OHLCV (`splits.py`) | Bảng train [V4] |
|---|---|---|
| Train | t và `label_end_date` đều ≤ 31/12/2024, nên t cuối = 24/12/2024 (ĐKL) | t ≤ 31/12/2024 (ĐKL) |
| Val | 01/01–30/06/2025, t ≥ 09/01/2025, nhãn kết thúc trong tập; t cuối 23/06/2025 | 09/01–30/06/2025 |
| Test | Từ 01/07/2025, t ≥ 08/07/2025 | 08/07/2025 → 16/09/2026 |
| Khoảng đệm | `split = none`, 940 mẫu | `embargo_1`, `embargo_2`, mỗi đoạn 235 dòng |
| Walk-forward | Năm Y: train nhãn kết thúc < 20/12/(Y−1); test t và nhãn cùng trong Y | 3 fold dev F2023, F2024, Fval |

Luật chung của dự án (`CLAUDE.md`): chọn epoch, ngưỡng, checkpoint trên inner (10% ngày cuối train, purge 5 phiên); val để chấm; CI bootstrap khối 5 phiên; không dùng `split == "test"` trước khi đóng băng; bỏ dòng `embargo_*`.

Cột cấm đưa vào mô hình (`CLAUDE.md`): `label_*`, `excess_*`, `forward_return_5d`, `sigma_idio60`, `explanation_vi`, `kich_ban`, `nguoc_kich_ban`, `gt_*`, `audit_*`, `head1_mask`, `head2_mask`, `label_end_date`, mọi `raw_*`, nhóm token `esg`, `bctc`.

### 6.6. Phát hiện mới: `mt_*` nhìn trước tối đa một phiên Mỹ

**Mức:** ĐKL, phiên này đo trực tiếp. Tài liệu dự án chưa ghi. Cần nhóm xác nhận trước khi đưa vào báo cáo.

- `04_package_and_audit.py` tra `macro_dict.get(d)`: lấy dòng cùng ngày d cho mẫu ngày d, thiếu mới lùi về ngày ≤ d. Không có độ trễ.
- Nguồn `MP:pc1_upload_20261026/Capstone_Project_FPT/crawler_Data/macro_indicators.csv`: 2.677 dòng, 04/01/2016 → 23/09/2026, cột `dxy`, `us10y`, `brent_oil`, `usdvnd`.

| Phép đo | Cùng ngày | Lệch 1 ngày |
|---|---:|---:|
| `dxy` của file so Yahoo `DX-Y.NYB`, tỷ lệ khớp < 0,01% | 99,95% (n 1.884) | 4,44% |
| `brent_oil` so Yahoo `BZ=F` | 100% (n 1.885) | 2,32% |
| `usdvnd` so Yahoo `VND=X` | 100% (n 1.942) | 29,23% |
| Tương quan token `mt_dxy_ret5(t)` với Yahoo ret5 ngày Mỹ | d = t: 0,9758 | d = t − 1 ngày lịch: 0,7857 |
| Đối chứng token `usd_ret5(t)` (đúng PIT) | d = t: 0,8053 | d = t − 1 ngày lịch: 0,9997 |

Đọc: dòng ngày d của file chứa giá đóng cửa Mỹ ngày d. Giá đó có khoảng 03–05h sáng VN ngày d+1 (`source_audit.md`), sau 14:45 ngày d.

**6/8 cột bị ảnh hưởng:**
- `mt_brent_ret5`, `mt_brent_ret20`, `mt_dxy_ret5`: đã đo trực tiếp ở bảng trên.
- `mt_us10y_diff5`: chưa so riêng, suy ra từ cùng file và cùng cách tra.
- `mt_vcb_ret5`: `usdvnd` trùng Yahoo `VND=X` cùng ngày; giờ chốt của `VND=X` chưa xác minh.
- `mt_macro_stress_index`: tính từ `dxy_ret5`, `brent_ret5`, `vcb_ret5`.

**2/8 cột không thuộc phát hiện này:** `mt_mkt_ret5`, `mt_mkt_vol20` tính từ giá đóng cửa cổ phiếu VN, cùng giả định "biết giá đóng cửa lúc 14:45" như nhóm `tech`.

Phạm vi ảnh hưởng:
- **MHQc 79 cột là model chấm test một lần ngày 25/10** (`BAO_CAO_CHINH.md` mục 3), và manifest `MHQc_final` có đủ 8 `mt_*` (ĐKL).
- Cả `MHQc_final` và `MHQc_live` đều dùng token sha `d0c512b1…` (`ob_lag1`, ĐKL), nên phần sổ lệnh và khối ngoại của model chấm test đã lùi 1 phiên. Phát hiện này chỉ liên quan `mt_*`.
- `MHQc_live` 65 cột không có `mt_*`, nhưng bỏ vì hết nguồn, không phải vì lý do PIT.
- Chỉ số gián tiếp: dev MHQc TB 0,561, MHQc_live TB 0,560 (`BAO_CAO_CHINH.md`, CTL). Chênh 0,001 gồm cả phần bỏ `tab_*`. Bản 65 cột không chấm test. **Chưa đo riêng ảnh hưởng của `mt_*`.**
- Macro giống nhau cho cả 48 mã trong một ngày, còn nhãn so trong cùng ngày, nên về lý thuyết tác động hạn chế (`01_THAY_DOI_DU_LIEU.md` mục 3.1).

### 6.7. Test tự động

| Bộ | [TL] CTL | [MP] chỉ collect, **chưa chạy** (ĐKL số lượng) |
|---|---|---|
| OHLCV | 16/16 đạt; chưa chạy lại ngày 11/10 | 31 test: `test_datafetch` 11, `test_formulas` 4, `test_labels` 4, `test_leak` 1, `test_market` 5, `test_phase2` 3, `test_runtime` 3 |
| Macro | 29/29 đạt, chạy lại 11/10 (28/28 ở vòng 3) | 34 test: `test_macro` 29, `test_atomic_write` 2, `test_stale_fallback` 3 |

Trong phiên này không chạy test. Lệnh collect dùng `-p no:cacheprovider` và `PYTHONDONTWRITEBYTECODE=1` để không ghi file.

### 6.8. 34 kiểm tra toàn vẹn

Đây là `checks` trong `MANIFEST.json` do `export_db.py` sinh, **khác với 34 test macro** ở trên. ĐKL: 34/34 đạt ở cả [PC1] và [MP].

- 18 kiểm khóa chính: duy nhất và không NULL cho 9 bảng.
- 16 kiểm nội dung:
  1. Mọi mã cùng số phiên và đủ mã trong config.
  2. OHLC hợp lệ, low > 0.
  3. `close` trong trần/sàn.
  4. Phiên no_trade có giá và volume là NULL ([MP] 559 dòng).
  5. `volume` > 0 ở phiên có giao dịch.
  6. `foreign_owned_pct` trong [0, 1].
  7. Khóa ngoại `features_daily` → `ohlcv_daily`.
  8. Khóa ngoại `features_explain` → `ohlcv_daily`.
  9. Khóa ngoại `labels` → `ohlcv_daily`.
  10. `label_end_date` > `date`.
  11. `split` hợp lệ.
  12. Khóa ngoại `annual_summary` → `dim_stock`.
  13. `macro_daily` phủ mọi phiên OHLCV.
  14. `effective_session` thuộc lịch phiên.
  15. Không có ngày tương lai.
  16. `avail_date` ≥ `obs_date`.

Tái lập: [TL] OHLCV 15 file, macro 30 file (vòng 3) SHA-256 trùng khi chạy hai lần. SQLite `integrity_check` ok (CTL).

---

## 7. Hạn chế đã biết

**Về nguồn gốc số liệu**
1. Giá chưa đối chiếu với số gốc HOSE/HNX, chỉ so Vietcap với SSI. `spotcheck.py` có sẵn cách lấy mẫu, nhưng không thấy `data/spotcheck_filled.csv` trên minipc (ĐKL), tức chưa làm.
2. Chưa xác định nguồn nào đổi cách tính khối lượng từ 2023. Có thể có điểm gãy nhỏ ở `volratio`, `logval20`.
3. Độ đúng của tỷ giá, Yahoo, FRED so với nguồn gốc chưa đánh giá được.
4. Bản ghi SBV trước 2025 không có giờ đăng thật, quy tắc `d ≤ t` dựa trên giả định.
5. Lịch công bố FRED Brent chưa xác minh, độ trễ 14 ngày là cận an toàn.
6. Giá xăng chỉ một nguồn, còn 65 kỳ thiếu [MP], năm 2021 phủ 18%. Không khớp số tham chiếu 117 kỳ.
7. Lãi suất điều hành 2019–2023 lấy từ nguồn thứ cấp.
8. vnstock bản cộng đồng giới hạn 8 năm dữ liệu 1D; Yahoo chỉ dùng cá nhân/nghiên cứu (`source_audit.md`).

**Về chọn mẫu**
9. 48 mã là mã lớn đang giao dịch, chưa kiểm chứng thiên lệch chọn mẫu.
10. ITA ngừng giao dịch từ 25/09/2024: 522 dòng no_trade [MP].
11. Chuỗi khoảng 6,7 năm, mỗi ô ngành × driver có ít đợt cú sốc.

**Về đặc trưng**
12. `dist_hi252`, `dist_lo252` thiếu 7,43% và `mom_120_20` thiếu 2,61% trên mẫu hợp lệ [MP] (7,5% và 2,65% [TL]). Cờ `m_hilo`, `m_mom` đã có nhưng không vào mô hình.
13. `fown_chg20` có 1.058 dòng (1,3%) \|z\| > 10, do thang MAD rất nhỏ [TL].
14. Trôi phân phối: `logval20` trung vị z trên test +0,65; `fnet5` −0,30 [TL]. Macro: `policy_recent_change` +1,17 SD, `usd_vol20` +0,89, `usd_ret20` −0,85, `vni_dd252` +0,76 từ train sang val (`10_danh_gia_data_v2.md`).
15. Model dùng hai nguồn giá: `ohlcv_window` từ vnstock, `tech` từ Vietcap + SSI (mục 4.7).
16. `mt_*` dùng giá Mỹ cùng ngày (mục 6.6).
17. Hai chỗ dùng thông tin sau t ở bước hợp nhất (mục 6.2).
18. Scaler token và k fit trên cả train, fold 2023/2024 hơi nhìn trước.
19. `POLICY_FROZEN` trong bản live: `policy_last_change_pp`, `policy_recent_change` lấy phiên train cuối, không cập nhật.

**Về nhãn và đánh giá**
20. Tỷ lệ nhãn tăng lệch giữa các tập: train 52,8%, val 55,5%, test 46,6% (dùng AUC hoặc MCC thay độ chính xác thô).
21. MCC lớn nhất vượt kỳ vọng 0,03 ở cả [TL] và [MP].
22. `limit_lock_t` 3,98% mẫu đóng cửa ở trần/sàn; tại 21/10 mới là cờ, chưa dùng khi tính lãi lỗ (`NM/README.md`, CTL).
23. Mọi "tín hiệu" mức ngày mong manh: AUC đổi tới ±0,06 chỉ vì đổi tập dòng (D39).
24. IC `obi5` dao động theo offset: 0,0344–0,0583 [MP], rộng hơn dung sai ±0,005.
25. Macro chưa chứng minh được sức dự báo. Bảng ngành không tách khỏi placebo. 0 thẻ strong.

**Về vận hành**
26. Thống kê đặt lệnh SSI còn bị sửa sau ngày giao dịch (mục 3.6).
27. Dữ liệu minipc đổi mỗi ngày. `14_de_xuat_nhan_v4.md` ghi: khóa theo sha trong `MANIFEST.json`, không đọc schema sống vì cron chạy `DROP SCHEMA finstar CASCADE`.
28. Pipeline hằng ngày có lần lỗi (27/10, 29/10), tự chạy lại lúc 20:00 thành công.
29. Tải giá dùng User-Agent giống trình duyệt, khác chính sách của nguồn macro.

**Chưa làm:** đối chiếu giá với sàn; VIX, UST10Y; `fx_prem`, `ib_on`, `cpi_yoy`; nguồn tỷ giá đầy đủ hơn.

---

## 8. Bộ slide Phase 2

**Không tìm thấy** `FinSTAR_DuLieu*.pptx` lẫn `build_deck.js`. **Không trích được dàn ý 30 slide.** Không tự dựng lại dàn ý từ trí nhớ.

Đã tìm:

| Nơi | Cách tìm | Kết quả |
|---|---|---|
| PC1 ổ D: | `find /d` toàn ổ, không giới hạn độ sâu | Không có |
| PC1 ổ C: | `find /c -maxdepth 7` (trừ Windows, Program Files, Temp, `.conda`, `node_modules`); `find /c/Users -maxdepth 8` | Không có |
| `C:\Users\NhatBang\OneDrive\Desktop\finstar\` | Đường dẫn gốc trong tài liệu | Thư mục không tồn tại trên PC1 |
| PC1 ổ Z: | Ổ mạng `\\100.82.138.69\SharedData`, đang mất kết nối | Không đọc được từ PC1 |
| minipc toàn ổ | `find / -xdev`, cộng `/mnt /media /srv /data /opt` | Không có |
| minipc `~` | `find ~ -iname "*dulieu*"` | Không có |
| Lịch sử git | `git log --all` với `*build_deck*`, `*DuLieu*`: 3 repo trên PC1, repo `FPT_Capstone` trên minipc | Không có commit |
| Knowledge OS | Tìm `FinSTAR_DuLieu` | Chỉ 2 đoạn nhắc tên, cùng nội dung Phase 8 và báo cáo tổng hợp |
| `FC/Report/` | Liệt kê | Chỉ có `.docx`, `.xlsx` |

Tìm thấy một thứ gần giống nhưng **không phải**: `MP:pc1_upload_20261026/_backup/BCTC_Crawler_20261014/worktree/BCTC_Process/slides/presentation_deck.html` (22 KB, 04/10), thuộc khối BCTC, trước ngày dựng bộ `FinSTAR_DuLieu`.

Khả năng cao nhất: file nằm trên máy laptop cũ. Phase 6 ghi máy chạy pipeline 7,5 GB RAM, đường dẫn dự án là `C:\Users\NhatBang\OneDrive\Desktop\finstar\`, không phải PC1. Đây là suy luận, cần người dùng tìm trên máy đó hoặc OneDrive.

Điều biết được về bộ slide, **chỉ theo tài liệu** (`phases/08_...` mục 4, `phases/09_...` mục 4, `00_BAO_CAO...` mục 11):
- 30 slide, bốn khối dữ liệu: BCTC, tin tức, giá và vĩ mô, báo cáo thường niên.
- Dựng bằng `pptxgenjs` từ `slides/build_deck.js`; sơ đồ và biểu đồ là hình khối gốc, sửa được.
- Mục 03 "Giá và vĩ mô" là slide 15–21, có ghi chú diễn giả (lời nói + số thật).
- Slide 16: nguyên nhân lệch khối lượng; ghi chú đã sửa từ "Vietcap thiếu phiên ATC" sang suy luận lô lẻ.
- Slide 18: ρ = 0,207 (hiệu ứng qua đêm).
- Slide 20: bảng bốn fold, thêm ngày 11/10 vì chỉ nêu fold 2023 dễ gây hiểu lầm.
- Ba tên file: `FinSTAR_DuLieu.pptx` (gốc), `FinSTAR_DuLieu.before_notes.pptx` (trước khi sửa), `FinSTAR_DuLieu_v2.pptx` (bản cuối). `build_deck.js` cập nhật 09/10 20:39 và 11/10 20:06.
- Chỉ slide 20 và ghi chú 15–21 khác bản trước (đã so từng slide, theo tài liệu).

---

## 9. Mâu thuẫn giữa các nguồn

Không tự chọn. Cột "Đã kiểm" chỉ nói dữ liệu hoặc code hiện đang ghi gì.

| # | Chủ đề | Nguồn A | Nguồn B | Đã kiểm |
|---|---|---|---|---|
| 1 | 48 mã | `Data.md` mục 2 có BCM, GVR, HCM, HDC, KDC, NLG, PVS, REE, TPB | `Stock_universe.json`, `config.yaml` có FRT, GMD, HAH, NKG, SAB, VCI, VJC, VND, VRE | Dữ liệu dùng bản B. Lệch đúng 9 mã mỗi bên |
| 2 | Sàn | `Data.md`: "HOSE & HNX", PVS ở HNX | `Project_proposal.md`: "48 mã HOSE" | `dim_stock`: 47 HSX, ITA UPCOM |
| 3 | Số nhóm ngành | `Data.md`, `Stock_universe.json`: 10 | `sector_map.csv`: 8; vocab token: 7 | Cả ba đang tồn tại |
| 4 | 21 đặc trưng | `Data.md` 3.5: `ret_1d`, `rsi_14`, `skew_20d`, `kurt_20d`, `turnover_rate_20d`, `price_band_pos`, `is_distressed_ticker`… | `features.py` `MODEL_FEATURES` | Dữ liệu dùng bản code. Chỉ 5 tên trùng: `hit_up5`, `obi5`, `szr5`, `dist_hi252`, `dist_lo252`. `hit_up5` nghĩa khác: `Data.md` "đóng cửa tăng", code "kịch trần" |
| 5 | 12 biến vĩ mô | `Data.md` 4.2: `brent_usd`, `dxy_index`, `us10y_yield`, `vcb_usd_vnd`, `macro_stress_index`, `sp500_ret1d_overnight`, `interbank_rate_proxy`… | `macro_use_in_model.json`: 12 cột usd, brent, spx, vni | 10/12 tên của `Data.md` ứng với vector `macro_tabular` 12 chiều trong `04_package_and_audit.py`, không phải 12 cột finstar. 2 tên còn lại (`sp500_ret1d_overnight`, `interbank_rate_proxy`) thay cho `mkt_ret5`, `mkt_vol20` và không có trong code. `Data.md` gọi nhóm này "0 Leakage", trong khi mục 6.6 cho thấy vector này dùng giá Mỹ cùng ngày |
| 6 | Nguồn vĩ mô | `Data.md`: có GSO, không có vnstock | `README_macro.md`: SBV, MOIT, Vietcombank, Yahoo, FRED, vnstock | Không có chuỗi GSO trong `macro_series` |
| 7 | Tên file | `Data.md`: `windows.npy`, `features_z.npy`, `labels.npy`, `ohlcv_clean.csv` 35 cột, `macro_features_pit.parquet` 1.684 × 14 | `out/`: `windows_X.npy`, `features_z.parquet`, `samples_index.parquet`, `ohlcv_clean.parquet` | Tên trong `Data.md` không có trên minipc |
| 8 | Nguyên nhân lệch khối lượng | `Data.md`: "Do từ 2023 Vietcap tính cả lô lẻ", nói như sự thật | Phase 8: suy luận, chưa có xác nhận. Comment `config.yaml`: "Vietcap thiếu phiên ATC" | Chưa có xác nhận nhà cung cấp |
| 9 | Luật 5% khối lượng | `Data.md`, `00_BAO_CAO`: lấy SSI khi lớn hơn 5% | `reconcile.py`: chỉ khi giá hai nguồn lệch | Code như B |
| 10 | Bảng cải tiến | `Data.md` 3.3 đề "18 cải tiến", liệt kê 10 dòng, dòng 10 "điểm hòa vốn nhãn" | `00_BAO_CAO` mục 8: 18 dòng, không có mục đó | Dòng 10 của `Data.md` không có nguồn đối chứng |
| 11 | Giờ khả dụng OHLCV | `Data.md` 8.1: "sau 15:00 ngày T" | `DATA_DICTIONARY_MACRO.md`, `task.md`: coi biết lúc 14:45 | Code dùng dữ liệu đến hết t |
| 12 | Giờ cắt tin | `Data.md`: sau 15:00 sang phiên sau | `calendar.py`, D21: sau 14:45 | Code OHLCV là 14:45 |
| 13 | Brent | [TL]: thay 9 ngày; `DECISIONS.md` [MP]: 10 ngày | `config.yaml`: `brent_fred_replace: false` | 0 ngày thay (`macro_series`) |
| 14 | Mốc 403 SBV | [TL]: 07/10/2026 07:35:35Z | `DECISIONS.md` D43, `source_audit.md` [MP]: 17/10/2026 08:26:21Z | Không kiểm được; báo cáo tự sinh có thể lấy thời điểm khác |
| 15 | Gộp SBV | [TL]: 320 bản, 333/325 dấu thời gian | [MP]: 323 bản, 352/344 | Khác do dữ liệu thêm; D3 ghi 344/352 |
| 16 | `revisions.jsonl` | [TL]: 0 dòng | [MP]: 14.748 dòng | ĐKL bản B |
| 17 | Số test | [TL]: 16 OHLCV, 29 macro | [MP] collect: 31, 34 | Chưa chạy |
| 18 | PostgreSQL | [TL]: chưa chạy thử | `daily.py`: `pg_import`, `pg_verify` chạy ok 30/10 | Bản B đang chạy |
| 19 | `sample_id` | D16, Phase 9: 0..N−1 | D28: hash 63 bit; bảng train: `ACB_20200102` | Ba dạng ở ba chỗ. `macro` `acceptance_report` mục 9 vẫn in "sample_id = số thứ tự dòng: True" |
| 20 | Cột `features_daily` | Phase 8: 25 | [PC1], [MP]: 27 | Thêm `m_hilo`, `m_mom` |
| 21 | Lãi suất điều hành | [TL]: 1 bản ghi, trước đó NaN | Token: 17 dòng từ 2019 | Hai bản song song |
| 22 | `vcb_ret5` | Tên gợi ý tỷ giá Vietcombank | Dữ liệu trùng Yahoo `VND=X` 100% | ĐKL bản B |
| 23 | Survivorship | `Stock_universe.json`, `Data.md`: đã chống | `00_BAO_CAO`, Phase 9: chưa kiểm chứng | Không có mã đã hủy niêm yết |
| 24 | Nguyên nhân thiếu xăng | `Data.md`: "MOIT thay đổi cấu trúc bảng" | `source_audit.md`: nhiều trang chỉ có PDF, kỳ không có trang | Theo B |
| 25 | Cửa sổ `Data.md` | `[Open, High, Low, Close, Volume]` | Kênh log tỷ lệ, hai công thức (mục 4.7) | ĐKL |
| 26 | Docstring `ohlcv_features` | "V đã z-score" | `04_package_and_audit.py`: ln((V+1)/(VMA+1)) | Code như B |
| 27 | Macro fold 2023 | [TL] (c1) 0,5685, +0,0751 | [MP] (c) 0,5728, +0,0794 | Hai ảnh chụp |

`Data.md` ghi trạng thái "PRODUCTION READY & HARDENED". Với các dòng 1, 4, 5, 6, 7, 10 ở trên, **không nên chép thẳng phần OHLCV và vĩ mô của `Data.md` vào báo cáo** mà không đối chiếu. `Data.md` mục 10.3 còn chứa chuỗi kết nối DB có mật khẩu dạng chữ thường; không chép đoạn này vào báo cáo.

---

## 10. Chưa đọc được / còn thiếu

**Không tìm thấy trên PC1 và minipc**
- `FinSTAR_DuLieu*.pptx`, `build_deck.js` (mục 8).
- `build_token_features.py`: script gốc dựng token. Công thức `trade`, `cal` trong hồ sơ lấy từ bản live `build_live_features.py`.
- Công thức `policy_last_change_pp`, `policy_recent_change`. Chỉ có tham số scaler và tên cột.
- `CHANGELOG_PIT`, được nhắc trong comment `clean.py`.
- `macro/handover_macro/` và tài liệu trong đó (`PIT_CONVENTION`, `USAGE_RULES`, `KNOWN_LIMITS`, `REPRODUCE`, `SECURITY_SCAN`), `round4_calendar_check.json`. Bảng c0/c1 vì vậy chỉ theo tài liệu.
- `data/diag_volume.json`, `data/spotcheck_filled.csv`.

**Chỉ đọc một phần** (đọc đầu file, danh sách hàm, hoặc tìm theo từ khóa)
- `pipeline_macro/`: `report.py` (115 KB, sinh văn bản báo cáo), `run.py`, `checks.py`, `evaluate.py`, `handover.py`, `round4.py`, `fetch.py`, `sources/moit_manual.py`, `sources/moit_fill.py`, `sector/events.py`, `impact.py`, `regimes.py`, `sensitivity.py`.
- Chưa đọc: `sector/run_sector.py`, `sector/cards.py`, `sbv_backfill.py`, `macro/pipeline_macro/splits.py`.
- `ohlcv/pipeline/report.py`, `io.py`: chưa đọc thân hàm.
- `ohlcv/tests/`: đọc `test_formulas`, `test_labels`, `test_phase2`, `test_leak`; `test_datafetch`, `test_market`, `test_runtime` chỉ đọc tên test.
- `macro/tests/test_macro.py`: đọc tên test và vài đoạn.
- `finstar/pg_import.py`, `pg_verify.py`, `pg_common.py`: chưa đọc.
- `macro_sector_report.md`: 30 dòng đầu. `eval_results.json`, hai thư mục snapshot macro: chưa đọc.
- `Script_auto_crawl/crawl_*.py`: ngoài phạm vi. README, `run.sh`, `systemd/` đã đọc.

**Chưa kiểm**
- Chưa chạy test nào, chỉ collect.
- Chưa so `us10y` với nguồn ngoài.
- Chưa đo riêng ảnh hưởng của `mt_*` lên AUC.
- Chưa đọc kết quả `build_live_features.py --check`, nên chưa xác nhận công thức `trade`, `cal` khớp token gốc.
- Chưa đo ảnh hưởng của hai chỗ dùng thông tin sau t ở `reconcile.py`.
- Chưa xác nhận bằng dấu thời gian rằng giá đóng cửa có lúc 14:45.
- Ổ Z: mất kết nối từ PC1, chỉ quét được phần tương ứng qua minipc.
