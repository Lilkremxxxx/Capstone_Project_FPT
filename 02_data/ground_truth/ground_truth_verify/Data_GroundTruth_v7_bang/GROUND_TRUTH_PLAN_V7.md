# Ground truth: trạng thái, quyết định và kế hoạch v7 (tài liệu bàn giao)

> Cập nhật: 2026-10-17. Đọc file này trước khi làm tiếp phần ground truth.
> Liên quan: `README.md` (v6 đã xong), `SPEC_V7_FEATURES.md` (chuẩn kỹ thuật cho module feature), `../DB_CATALOG.md` (database).

## 1. Bối cảnh

Đồ án: model Transformer đa phương thức (OHLCV, BCTC, tin tức, ESG/BCTN, vĩ mô), đa nhiệm cho 48 mã cổ phiếu Việt Nam:

- **Head 1, dự báo:** hướng 5 phiên (UP/FLAT/DOWN) và excess return 5 phiên.
- **Head 2, giải thích:** sinh lời giải thích vì sao.

Ground truth = nhãn cho head 1 + lời giải thích mẫu cho head 2.

## 2. Trạng thái hiện tại

| Hạng mục | Trạng thái | Ở đâu |
|---|---|---|
| Nhãn head 1 (`label_direction`: -1 FLAT, 0 DOWN, 1 UP; `excess_return_5d`) | **Xong, đã kiểm chứng.** Lấy từ v5 của team BCTC; worker QA tái lập khớp 100% (benchmark là trung vị 48 mã, deadband ±1%); 0 vi phạm embargo | `finstar_gt.ground_truth_v6`, `reports/A1_label_audit.md` |
| Ground truth giải thích **v6** (template tất định, 4 trụ cột + kết luận theo tín hiệu) | **Xong**: 79.676 mẫu, kiểm định A1–A3 đều 0 vi phạm | `finstar_gt.ground_truth_v6`, `data/ground_truth_v6.parquet`, `README.md` |
| Feature cho lời giải thích **v7** | **Đang làm**: 6 worker chạy song song (mục 7) | `scripts/v7_*.py`, `data/work/feat_*.parquet` |
| Module "trí nhớ" (biến cố trong quá khứ) | **Chưa làm**: Claude tự viết phần lõi (mục 5) | `scripts/v7_memory.py` (dự kiến) |
| Viết lời giải thích kiểu chuyên gia bằng LLM | **Tạm dừng** theo quyết định của người dùng, chờ đủ dữ liệu ESG (mục 9) | |

## 3. Quyết định đã chốt (không bàn lại)

1. Nhãn: **3 lớp của v5** (excess so với trung vị 48 mã, ±1%). Giữ nguyên split và embargo của v5.
2. Database: **mỗi module một schema**. `finstar` thuộc OHLC (cron xoá và dựng lại hằng ngày), các schema khác là `news`, `esg`, `bctc`, `finstar_gt`. Bảng ground truth chỉ ghi vào **`finstar_gt`**, tạo bảng mới có version, không ghi đè.
3. Giá đưa vào text là **giá thô của phiên t** (`ohlcv_daily`). Không dùng giá điều chỉnh của vnstock (`public.stock_prices_vnstock`) vì lộ thông tin chia tách tương lai.
4. Tin tức dùng **News V2.2** (cửa sổ 5 phiên, đăng ≤ 14:15 ngày t; mốc quyết định 14:45).
5. **Mọi số trong lời giải thích phải có trong prompt** của cùng mẫu (kiểm định A1).
6. **Chưa chạy thử viết lời giải thích bằng LLM** cho tới khi có bảng ESG còn thiếu và dữ liệu ESG được làm sạch.
7. Người dùng cho phép dùng cả 6 worker agy (acc1–acc6).

## 4. Nguyên tắc cho lời giải thích v7 ("giống chuyên gia")

- **Chọn lọc, không liệt kê:** mỗi lời giải thích chỉ dùng 4–6 dữ kiện nổi bật nhất trên mọi modality. Prompt vẫn chứa đủ fact sheet. Mục tiêu khoảng 300–450 token cho lời giải thích (v6 hiện p50 676, p99 1.012).
- **Bối cảnh lịch sử theo hai nghĩa:**
  1. *Mức thường*: giá trị hôm nay bất thường đến đâu so với lịch sử của chính mã (mức nổi bật, `expanding_z`).
  2. *Trí nhớ*: các biến cố cụ thể trong quá khứ (bê bối, sập giá, lãi kỷ lục…) và phản ứng của giá lúc đó.
- **Khung cố định:** luận điểm chính → bằng chứng → bối cảnh lịch sử → yếu tố ngược chiều → kết luận và rủi ro.
- **Chống "hợp lý hoá sau sự kiện":** lời giải thích được viết khi đã biết nhãn, nên:
  - Bắt buộc có yếu tố ngược chiều.
  - Cho phép kết luận "dữ liệu tại t chưa giải thích được biến động này".
  - Đánh giá mù (mục 9).
- **Không nhìn tương lai:** mọi dữ kiện chỉ dùng dữ liệu ≤ t. Nhãn của sự kiện quá khứ chỉ dùng khi cửa sổ 5 phiên của nó đã đóng (`LABEL_KNOWN_AFTER = 6` phiên).
- **Không khẳng định tương lai** ("sẽ tăng", "chắc chắn"). Dùng ngôn ngữ kịch bản.

## 5. Danh mục feature cho head giải thích, theo modality

Mỗi dữ kiện (`common.fact`) gồm: `modality`, `metric`, `value`, `unit`, `period`, `source_span`, `phrase_vi`, `salience`, `direction` ('+' thường có lợi cho hiệu suất tương đối, '-' bất lợi, None là bối cảnh).

### 5.1 OHLCV: giá, khối lượng, lịch sử giá (worker acc2 → `feat_ohlcv`)

| Feature | Nguồn | Mức nổi bật | Câu mẫu |
|---|---|---|---|
| Biến động phiên so với giá tham chiếu; chạm trần/sàn; số lần chạm trần/sàn trong 5 phiên | `ohlcv_daily` (close, ref, ceiling, floor), `features_daily.hit_up5/hit_dn5` | Quy tắc sự kiện hiếm | "Ba phiên liên tiếp chạm trần" |
| Gap mở cửa; chuỗi phiên tăng/giảm liên tiếp | `features_daily.gap`, `adj_close_pit` | z so với chính mã | "Giảm 6 phiên liên tiếp" |
| Biến động 20 phiên; Bollinger nén hoặc bung | `vol20`, `bbw` | z | "Biên độ dao động thu hẹp mạnh nhất trong 1 năm" |
| Khối lượng đột biến kèm hướng giá; OBV phân kỳ | `volratio`, `obv20` | z | "Khối lượng gấp 2,4 lần bình thường khi giá tăng" |
| Lợi suất 20 phiên; giá so với MA20/MA50; MA20 cắt MA50; RSI; MACD đổi chiều | `features_explain`, `features_daily` | z / ngưỡng | "RSI(14) 92, vùng quá mua" |
| **Lịch sử giá:** vị thế so với đỉnh/đáy 52 tuần (kèm ngày); sụt giảm từ đỉnh 3 năm và phục hồi từ đáy; đỉnh/đáy 52 tuần mới; số phiên kể từ đáy | `adj_close_pit` (không dùng tương lai) | Quy tắc + z | "Phục hồi 20,6% từ đáy 3 năm (12/02/2025) sau khi giảm 51,8% từ đỉnh 04/2022" |

Kiểm tra mốc: VIC 12/03/2025 → đỉnh 52 tuần 48.500 (10/04/2024), sụt 3 năm -51,8%, phục hồi +20,6%.

### 5.2 Tin tức (worker acc3 → `feat_news`)

| Feature | Nguồn | Câu mẫu |
|---|---|---|
| **Độ bùng nổ truyền thông:** số tin 5 phiên so với mức thường của mã, số nguồn, quy mô cụm (cùng một sự kiện được nhiều báo đưa lại), tốc độ tin 30/60 phút, HHI nguồn | `news.news_media_attention` (`intraday_atc`), `news_articles` | "Sự kiện được 7 nguồn đưa tin, số tin 5 phiên gấp 4 lần mức thường" |
| Nội dung: xúc tác chính và hướng tác động, số liệu chính (chỉ các figure có mask) | `catalyst_type_fixed`, `growth_direction_fixed`, `feat_*_adj` | "Tin KQKD tích cực: LNST quý +18% YoY" |
| Tin đối tác, ngành, vĩ mô liên quan | `news.news_context` | "Đối tác X vừa công bố…" |
| **Biến động mạnh mà không có tin** (biến động ≥ 2 lần độ lệch chuẩn ngày 20 phiên, 3 phiên không có tin doanh nghiệp) | giá + tin | "Giá giảm 5% nhưng không có tin doanh nghiệp" |
| **Tiền lệ:** mã từng phản ứng thế nào với cùng loại tin (số lần, tỷ lệ vượt/kém thị trường, trung vị, lần gần nhất) | tin + nhãn quá khứ (`LABEL_KNOWN_AFTER`) | "11/27 lần ra tin KQKD, VIC vượt thị trường" |

### 5.3 Vĩ mô, thị trường, ngành, khối ngoại (worker acc4 → `feat_market`)

| Feature | Nguồn | Câu mẫu |
|---|---|---|
| Trạng thái VN-Index: lợi suất 5/20 phiên, sụt giảm từ đỉnh 252 phiên | `macro_daily` | "VN-Index giảm 5,8% trong 20 phiên" |
| Sức mạnh so với VN-Index và so với trung vị ngành cùng ngày; beta | `features_daily.rs20/beta60`, ngành từ `esg_canonical_raw_v32.sector` (nhóm < 3 mã thì dùng `sector_group`) | "Thị trường giảm nhưng mã vẫn tăng, mạnh hơn nhóm ngân hàng" |
| Biến động vĩ mô đáng kể: USD/VND, DXY, Brent, S&P 500, giá xăng, lãi suất điều hành (tôn trọng `*_age_days`, không mô tả số cũ như số mới) | `macro_daily`, `macro_series` | "Tỷ giá USD/VND tăng 2,1% trong 20 phiên, mạnh nhất từ 2022" |
| Khối ngoại: mua/bán ròng 5/20 phiên so với thanh khoản, thay đổi tỷ lệ sở hữu 20 phiên, room ngoại sắp hết (< 5%) | `ohlcv_daily.foreign_*`, `features_daily.fown_chg20` | "Khối ngoại bán ròng 5 phiên, room còn 3%" |

### 5.4 BCTC theo quý (worker acc5 → `feat_bctc`, `bctc_filings_v7`)

| Feature | Nguồn | Câu mẫu |
|---|---|---|
| Tách từng kỳ BCTC thành chuỗi: doanh thu, LNST (YoY), biên gộp 4 quý, LCTT kinh doanh; ngân hàng: tổng thu nhập hoạt động, tăng trưởng tín dụng, nợ xấu, CASA | Dòng `BCTC ...` trong prompt v5 (team BCTC đã kiểm toán, đúng PIT) | |
| Chuỗi quý tăng/giảm LNST liên tiếp; biên lợi nhuận đổi hướng; LCTT âm trong khi có lãi | Chuỗi kỳ có `available_at` ≤ t | "LNST tăng trưởng 3 quý liên tiếp" |
| Độ mới: số phiên từ ngày công bố (≤ 10 phiên là "vừa công bố", đúng cửa sổ duy nhất có tín hiệu theo T08); cờ BCTC cũ > 120 ngày | `bctc_available_at` | "BCTC Q3 vừa công bố 2 phiên trước" |

### 5.5 ESG / BCTN (worker acc6 → `ESG_DATA_QUALITY.md`, `esg_evidence_clean`, `feat_esg`)

| Feature | Nguồn | Câu mẫu |
|---|---|---|
| Thay đổi so với BCTN năm trước: tỷ lệ thành viên độc lập, tỷ lệ nữ, quy mô HĐQT, số lao động | `esg_canonical_raw_v32` | "Tỷ lệ thành viên HĐQT độc lập tăng từ 20% lên 30%" |
| Thông lệ mới áp dụng (GRI, SDGs, kiểm kê khí nhà kính, năng lượng tái tạo, đảm bảo độc lập) | `esg_boolean_evidence_v32` | "Lần đầu công bố theo chuẩn GRI" |
| Độ mới của báo cáo (≤ 20 phiên là mới) | `esg_report_registry_v32.effective_session` | |
| **Trích dẫn BCTN đã lọc** (chiến lược, rủi ro, quản trị; ưu tiên `target`/`policy`/`actual`), cắt ở cuối câu ≤ 220 ký tự | `esg_evidence_clean` (từ `esg_evidence_corpus_v32`) | "BCTN 2024 (tr.45): «…»" |

### 5.6 Trí nhớ: biến cố trong quá khứ (Claude, `scripts/v7_memory.py`, **phần lõi xong 2026-10-17**, `tests/test_v7_memory.py` 3/3 đạt, gồm phép kiểm cắt dữ liệu tại t)

Đã làm: biến cố doanh nghiệp và sập/tăng vọt không rõ tin → `data/work/feat_memory.parquet`, `memory_episodes.parquet`. Có 1.961 biến cố-ngày; 44.179/79.676 mẫu có ít nhất 1 ký ức được nhắc. Chưa làm: trí nhớ thị trường và kỷ lục BCTC.

Ví dụ đầu ra thật:
- PNJ 15/09/2026: "PNJ từng kém thị trường 40,9 điểm % trong 20 phiên sau tin pháp lý/xử phạt (07/2026), đến nay chưa lấy lại mức giá trước sự kiện" (vụ giám đốc kiểm định bị bắt trong đường dây buôn lậu kim cương; giá giảm từ 65.000 xuống 18.250).
- ITA 15/03/2023: nhắc cả đợt "vượt thị trường 67,2 điểm % (11/2022) không có tin" lẫn "kém thị trường 25,4 điểm % sau tin pháp lý (08/2022)".

Quy tắc đã cài (tham số ở đầu file):
- Phản ứng đo từ giá đóng cửa **trước** ngày có tin, lấy mức chênh sâu nhất so với trung vị 48 mã trong 20 phiên.
- Ngưỡng: biến cố có tin ≥ 15 điểm % (cùng chiều với hướng tin); không có tin (từ e-3 đến e+5) ≥ 25 điểm %.
- Tin `legal_penalty` có hướng `not_applicable` được coi là tiêu cực (các tin bê bối ITA, PNJ đều bị gán nhãn như vậy).
- Biến cố chỉ được biết từ phiên e+21.
- **Gộp các ngày trong cùng một đợt phải làm tại thời điểm t**, chỉ trong số biến cố đã biết. Nếu gộp trên toàn bộ lịch sử thì một biến cố tương lai có thể xoá biến cố quá khứ, tức là rò rỉ; lỗi này đã gặp và đã sửa.
- Điểm = mức nặng × 0,5^(tuổi/250 phiên), nhân 1,5 với biến cố tiêu cực có tin.
- Chỉ nhắc khi điểm ≥ 20, hoặc khi cùng loại với tin hiện tại và mức nặng ≥ 15. Tối đa 2 ký ức, cách nhau > 20 phiên; ký ức thứ hai ưu tiên trái chiều với ký ức thứ nhất.
- **Hạn chế:** "sau tin X" chỉ là trùng thời điểm, không chứng minh nhân quả. Ví dụ VIC 07/2023 tăng 45 điểm % "sau tin KQKD", nhưng giai đoạn đó còn có sự kiện VinFast niêm yết. Khi viết lời giải thích phải giữ đúng cách nói "sau tin", không được viết "do tin".

Thiết kế ban đầu:

| Loại | Định nghĩa | Câu mẫu |
|---|---|---|
| **Biến cố doanh nghiệp** | Tin pháp lý, nhân sự, nợ, M&A... kèm **excess return cộng dồn 20 phiên so với thị trường** vượt ngưỡng, có độ bùng nổ truyền thông, và cửa sổ đo đã đóng trước t. Ghi kèm việc giá đã phục hồi chưa | "ITA từng giảm sâu hơn thị trường sau tin rà soát thuế (09/2022), đến nay chưa lấy lại mức giá trước sự kiện" |
| Sập giá không rõ tin | Excess 20 phiên ≤ ngưỡng nhưng không có tin doanh nghiệp quanh đó | "Từng giảm sâu hơn thị trường 30% trong 1 tháng (2022) mà không có tin doanh nghiệp" |
| Trí nhớ thị trường | Các giai đoạn tương tự (VN-Index giảm > 20% từ đỉnh, tỷ giá tăng sốc, chu kỳ lãi suất) và khi đó mã mạnh hay yếu hơn thị trường | "Lần gần nhất VN-Index giảm hơn 20% từ đỉnh là 11/2022, khi đó cổ phiếu giảm sâu hơn thị trường" |
| Kỷ lục BCTC | LNST cao hoặc thấp nhất lịch sử; quý lỗ đầu tiên sau chuỗi lãi | "LNST quý cao nhất kể từ 2020" |

**Quy tắc quy kết (bắt buộc):**

- Đo phản ứng bằng **excess return**, không bằng mức giảm tuyệt đối. Bằng chứng: DXG, NKG, PVD giảm 41–61% cuối 2022 chủ yếu do thị trường chung sập, không phải do tin của chính doanh nghiệp.
- Mỗi mẫu chỉ nhắc 1–2 ký ức. Ưu tiên: cùng loại với tin hiện tại > biến cố nặng nhất. Mức ưu tiên giảm dần theo tuổi của biến cố.
- ~~Dữ liệu cần kiểm tra: PNJ 2026~~ → **đã kiểm tra: biến cố thật** (03/07/2026 giám đốc kiểm định PNJ bị bắt; giá 65.000 → 18.250 vào 10/2026). Riêng bài "Cổ phiếu PNJ bất ngờ tăng vọt" bị gán `legal_penalty` là lỗi nhãn của một bài lẻ.

Số liệu thăm dò: 448 tin tiêu cực về pháp lý/nhân sự/nợ; 64 tin có mức giảm tuyệt đối ≥ 30% trong 60 phiên. Con số này chưa lọc theo excess, nên chưa phải số biến cố thật.

## 6. Chuẩn kỹ thuật

Xem `SPEC_V7_FEATURES.md`. Tóm tắt:

- Đầu ra `data/work/feat_<m>.parquet`, mỗi `sample_id` một dòng, gồm các cột `f_<m>_*` và `facts_<m>` (JSON).
- Phép kiểm cắt dữ liệu tại t là bắt buộc.
- Mọi số trong câu phải đi qua `fmt_*`.
- Tính vector hoá, mỗi module < 3 phút.
- Helper trong `scripts/common.py`: `expanding_z`, `fact`, `LABEL_KNOWN_AFTER`.

Đã đo: lịch sử giá cho 81.168 phiên mất 0,1 giây; tiền lệ sự kiện (15.651 sự kiện × 15 loại) mất 1,8 giây. Không cần đệ quy: tính cộng dồn theo thời gian rồi gán theo mốc.

## 7. Phân công worker (đợt 1, chạy từ 2026-10-17 ~16:40)

| Worker | Module | File phải tạo | Trạng thái |
|---|---|---|---|
| acc2 | OHLCV | `scripts/v7_feat_ohlcv.py`, `tests/test_v7_ohlcv.py`, `data/work/feat_ohlcv.parquet`, `reports/_log_v7_ohlcv.md` | đang chạy |
| acc3 | Tin tức | `scripts/v7_feat_news.py`, `tests/test_v7_news.py`, `feat_news`, `_log_v7_news.md` | đang chạy |
| acc4 | Vĩ mô / thị trường | `scripts/v7_feat_market.py`, `tests/test_v7_market.py`, `feat_market`, `_log_v7_market.md` | đang chạy |
| acc5 | BCTC quý | `scripts/v7_feat_bctc.py`, `tests/test_v7_bctc.py`, `feat_bctc`, `bctc_filings_v7`, `_log_v7_bctc.md` | đang chạy |
| acc6 | ESG: kiểm toán + evidence + feature | `scripts/v7_esg_quality.py`, `scripts/v7_feat_esg.py`, `tests/test_v7_esg.py`, `esg_evidence_clean`, `feat_esg`, `reports/ESG_DATA_QUALITY.md` | đang chạy |
| acc1 | Kiểm toán rò rỉ độc lập | `audit/a2_v7_leak_audit.py`, `reports/A2_V7_LEAK_AUDIT.md` | đang chạy |

Prompt gốc của từng worker nằm trong scratchpad của session (không lưu lâu dài). Nội dung chính đã ghi ở mục 5. Worker trả kết quả bằng tiếng Anh; báo cáo cho người đọc viết bằng tiếng Việt.

**Kết quả đợt 1 (xong khoảng 17:15).** 5 module đã có `feat_*.parquet`, worker tự báo test đạt. Claude chạy lại thì 46/47 test đạt. Review phát hiện:

- `market`: **mức nổi bật dùng dữ liệu sau t** (VND_20260525: giá trị và câu giống nhau khi cắt dữ liệu, mức nổi bật khác) → đang sửa ở đợt 2.
- Câu sai nghĩa/đơn vị: "tỷ lệ vượt kỳ vọng" (thực chất là vượt thị trường); thay đổi tỷ lệ phải dùng "điểm %"; "VN-Index cách đỉnh 0,0%"; số liệu trong tin không ghi ngày/kỳ → đang sửa ở đợt 2.
- **Thang mức nổi bật khác nhau giữa các module** (trung vị: ohlcv 2,0; news 1,2; market 1,35; bctc 0,8; memory 2,1). Bộ chọn dữ kiện (bước 4 ở mục 8) phải chuẩn hoá, ví dụ quy về phân vị trong từng module, tính trên tập train.
- Báo cáo `A2_V7_LEAK_AUDIT.md` bản đầu chạy khi mới có module BCTC. Bộ kiểm số của acc1 có lỗi (đọc "15,9%" thành "9%") và phép thử làm hỏng dữ liệu tương lai bị lỗi múi giờ → cần chạy lại sau khi acc1 sửa.

**Đợt 2 (chạy từ khoảng 17:30): sửa lỗi + thêm dữ kiện lịch sử (`hist_*`) cho từng modality.** ESG tạm hoãn, chờ bảng của bạn ESG (dự kiến đêm 17/10).

| Worker | Sửa | Lịch sử thêm vào |
|---|---|---|
| acc4 market | Rò rỉ mức nổi bật; câu chữ | Trí nhớ trạng thái thị trường (VN-Index giảm sâu/tăng mạnh, sốc tỷ giá) và cách mã đã phản ứng khi đó; hành vi trong khủng hoảng; chu kỳ lãi suất |
| acc2 ohlcv | Câu về đỉnh 52 tuần | "Cao/thấp nhất kể từ mm/yyyy" (monotonic stack); tiền lệ kỹ thuật (RSI, đỉnh/đáy mới, khối lượng đột biến, chạm trần/sàn, Bollinger nén) và kết quả 5 phiên sau; hiệu suất 1 năm/3 năm so với VN-Index |
| acc3 news | Câu tiền lệ (11/27 lần), số liệu tin có ngày | Kỷ lục số tin; chủ đề kéo dài (cùng xúc tác ≥ 3 phiên trong 60 phiên); xu hướng tỷ lệ tin tiêu cực; lần gần nhất có tin pháp lý/nhân sự/nợ |
| acc5 bctc | Đơn vị "điểm %", bỏ dữ kiện tầm thường | Kỷ lục LNST/doanh thu; điểm đảo chiều (quý lỗ đầu tiên…); YoY so với 8 quý; tiền lệ phản ứng sau công bố BCTC |

- 17:40: **acc3 hết quota** (khoảng 7 ngày nữa mới có lại, tức tới khoảng 24/10) khi đang làm dở module news. Phần còn lại giao cho **acc6**, làm tiếp từ file đang có. Đến hết 24/10, không giao việc cho acc3.

**Khi worker xong, việc của Claude:**

1. Đọc câu trả lời và log.
2. Chạy lại `pytest tests/`.
3. Review code (nhất là quy tắc rò rỉ và cách chọn mức nổi bật).
4. **Kiểm tra lại mọi kết luận mang tính phán đoán.** Worker từng báo quá tay khoảng 1/4 số phát hiện "nghiêm trọng".
5. Chạy `audit/a2_v7_leak_audit.py`.

## 8. Việc tiếp theo, theo thứ tự

1. Review và nghiệm thu 6 module đợt 1 (mục 7).
2. `v7_memory.py`: phần lõi đã xong (mục 5.6). Còn lại: trí nhớ thị trường (VN-Index giảm sâu, sốc tỷ giá, chu kỳ lãi suất) và kỷ lục BCTC, giao cho worker rảnh. Cho acc1 kiểm toán thêm module `memory`.
3. Chạy lại kiểm toán rò rỉ cho cả 6 module.
4. Thiết kế **bộ chọn dữ kiện**: chuẩn hoá mức nổi bật giữa các modality, chọn 4–6 dữ kiện, bắt buộc có ít nhất 1 dữ kiện ngược chiều nếu tồn tại, kèm 1 ký ức nếu có.
5. **Chờ** bạn ESG nạp lại `esg_evidence_contexts_v32` và `v_esg_model_ready_v32` vào schema `esg`, rồi đánh giá lại chất lượng evidence (dùng `ESG_DATA_QUALITY.md`).
6. Chạy thử viết lời giải thích bằng LLM trên **300 mẫu** (chia đều theo nhãn và split). Bắt buộc có kiểm duyệt tự động: số liệu thuộc fact sheet, đúng mã, đúng mốc thời gian, không có thông tin sau t. Bài trượt thì quay về template. Nhà cung cấp chưa chọn (**DeepSeek hay Gemini**; nhóm có key trong `CapstoneProject/.env`, Gemini có nhiều key xoay vòng).
7. **Đánh giá mù** khoảng 200 mẫu, so template v6 với LLM v7 theo mức thuyết phục, độ trung thực và tỷ lệ bịa. Viết thành một mục trong luận văn.
8. Chạy toàn bộ và nạp `finstar_gt.ground_truth_v7` (bảng mới, không ghi đè v6).

## 9. Vấn đề còn mở

| Vấn đề | Ai xử lý | Ghi chú |
|---|---|---|
| Thiếu `esg.esg_evidence_contexts_v32` và view `v_esg_model_ready_v32` | Bạn ESG nạp lại từ file gốc (máy Windows, `C:\Users\MSI\Desktop\BCTN`) | **Chặn bước 6** |
| Evidence ESG nhiễu OCR, kể cả đoạn gắn nhãn "OK" (tiêu đề, bảng, chữ bị cắt) | acc6 đo; bạn ESG sửa nguồn | Báo cáo `reports/ESG_DATA_QUALITY.md` |
| `macro_events` chỉ có 2 sự kiện lãi suất (19/06/2023) | Bạn làm vĩ mô | acc4 ghi nhận trong log |
| 9,6% mẫu dùng BCTC cũ hơn 120 ngày (105 kỳ chưa xác minh ngày công bố) | Bạn BCTC | VND, KDH, LPB, VPB, SHB |
| Độ dài v6 (tổng p99 1.752 token so với khoảng 1.000 của v5) | Người dùng | v7 nhắm 300–450 token cho lời giải thích |
| `pg_import.py` xoá cả schema `finstar` | Bạn giữ minipc | Không còn gấp vì các module đã có schema riêng; quy tắc: không đặt bảng mới vào `finstar` |
| Phân quyền (`db_ops/roles.sql`) và sao lưu `pg_dump` hằng đêm | Bạn giữ minipc | Đề xuất, chưa áp dụng. `cloud` là superuser |
| File mới chưa commit (`GroundTruth/`, `DB_CATALOG.md`, `db_ops/`) | Người dùng quyết | Repo có khoảng 100 file bị xoá chưa commit của người dùng; hỏi trước khi commit |

### Cập nhật 2026-10-17 khoảng 19:35 (đã làm tiếp)

- **Đã sửa lỗi rò rỉ ở `market`.** Nguyên nhân: bảng ngành `esg_canonical_raw_v32` có một dòng cho mỗi *báo cáo* (khoảng 6 báo cáo/mã, kể cả các báo cáo công bố sau t). Phép ghép nhân bản mỗi phiên theo số báo cáo tương lai, nên `expanding_z` bị lệch. Cách sửa: `compute()` chỉ giữ một dòng mỗi mã và assert số dòng không đổi sau phép ghép. Đã chạy lại `feat_market.parquet`; `tests/test_v7_market.py` 6/6 đạt; phép cắt dữ liệu tăng lên 30 mẫu, so sánh cả mức nổi bật.
- Đã giao lại đợt 2 cho acc4 (market: câu chữ + `hist_*`), acc2 (ohlcv), acc6 (news, làm tiếp), acc5 (bctc, làm tiếp), và acc1 (sửa script kiểm toán + thêm `memory`, chạy sau khi 4 worker kia ghi "## Đợt 2" vào log).
- **Prompt của worker giờ lưu trong `worker_prompts/`** (`_head_w2.md` + `w2_*.md`); câu trả lời nằm ở `worker_prompts/answers/`. Script truy vấn DB: `scripts/pg.sh`.
- Bảng ESG còn thiếu: lúc 19:30 bạn ESG vẫn chưa nạp.

### Cập nhật 2026-10-17 khoảng 21:30: đợt 2 xong

- 4 worker hoàn thành đợt 2 (ohlcv, news, market, bctc). Chạy lại `pytest tests`: toàn bộ đạt (49/49 trước khi sửa lãi suất).
- Kiểm toán độc lập acc1 (`reports/A2_V7_LEAK_AUDIT.md`): market, bctc, esg, memory đạt hết. Với ohlcv và news, bộ kiểm báo "lỗi số" ở các câu có nhiều con số ("2/3 lần…", "giảm 33,1% từ đỉnh"). Đây không phải lỗi: các số này lấy từ cùng nguồn và nằm trong prompt, nên vẫn qua A1. **Quyết định: chấp nhận câu nhiều số.** "1 mẫu lệch" của ohlcv thực chất là crash do bộ kiểm nhân giá ×1000 thành `inf`. Claude tự kiểm lại bằng cách nhân 1,5 lần dữ liệu sau t trên 10 mẫu (kể cả MSN_20220106): 0/10 thay đổi → không rò rỉ.
- **Lãi suất điều hành đã bổ sung** (người dùng cho phép ghi DB): `scripts/ref_sbv_policy_rates.py` → `finstar_gt.sbv_policy_rate_events` (9 quyết định 2020–2023 + mức nền 1870/2019, mỗi dòng có link nguồn; có kiểm tra chuỗi mức trước/sau). Cổng NHNN chỉ lưu mức hiện hành (cache 07/10/2026 xác nhận không đổi kể từ 19/06/2023). Module `market` giờ lấy lãi suất từ bảng này: "NHNN vừa tăng lãi suất tái cấp vốn lên 6,0% (hiệu lực 25/10/2022)", "Lãi suất tái cấp vốn giữ nguyên 174 phiên kể từ lần giảm gần nhất (10/2020)". `f_market_hist_policy_direction`: +1 nếu lần đổi gần nhất là giảm, -1 nếu là tăng.
- Sửa đơn vị: chênh lệch lợi suất so với thị trường/ngành dùng "điểm %" (market rs20, các đợt thị trường tương tự; bctc phản ứng sau công bố). Biến động của chính chỉ số/giá vẫn dùng "%".
- **BCTC:** bạn BCTC cho biết đã xử lý ngày công bố 1–2 ngày trước; ngày công bố thật không phủ hết được → giữ là hạn chế (9,6% mẫu). Phạm vi mẫu vẫn là 2020–2026; BCTC 2019 chỉ là ngữ cảnh cho mẫu đầu 2020 (nhóm chưa quyết, không bắt buộc).
- Thiết kế đã thống nhất với người dùng: **2 tầng**. Tầng 1 = ground truth thành phần theo từng modality (cột `gt_<modality>_vi`). Tầng 2 = lời giải thích tổng hợp: chọn lọc, nối ý và kết luận trên tầng 1, không thêm dữ kiện mới. Giữ cả "nối đơn giản" (giống v6) làm baseline để so sánh.
- Việc tiếp theo: (1) đoạn thuyết minh tầng 1 cho từng modality + bộ chọn dữ kiện; (2) ESG khi có bảng; (3) LLM tổng hợp tầng 2 (chờ người dùng đồng ý + chọn DeepSeek/Gemini).

### Cập nhật 2026-10-17 khoảng 22:00: ground truth tầng 1 xong

- `scripts/06_layer1.py` → `data/work/gt_layer1.parquet` (23 giây, không dùng LLM). Mỗi mẫu có các cột `gt_ohlcv_vi`, `gt_market_vi`, `gt_news_vi`, `gt_bctc_vi`, `gt_memory_vi` (memory để trống khi không có gì đáng nhắc). Mỗi đoạn gồm tối đa 4 dữ kiện nổi bật nhất của modality đó; câu nào chỉ nhắc lại con số đã nói thì bỏ. Thêm `facts_all_json` (mọi dữ kiện + `sal_pct` = phân vị mức nổi bật trong từng module, tính trên tập **train**, + cờ `in_layer1`) làm đầu vào cho bộ chọn dữ kiện tầng 2.
- Độ phủ: ohlcv 78.728, market 78.203, news 71.496, bctc 75.435, memory 44.179 / 79.676 mẫu. Token (Qwen2.5) khi ghép đủ 5 đoạn: p50 412, p95 561, p99 588.
- ESG chưa có trong tầng 1 (chờ bảng contexts). Khi có, thêm `gt_esg_vi` và chạy lại script.
- **Tầng 2 (LLM):** người dùng có 6 tài khoản agy pro và muốn dùng chúng thay cho API. Lưu ý quota: acc3 hết quota tuần sau khoảng 1 ngày làm việc. 79.676 mẫu, gom 10–20 mẫu mỗi lần gọi, là khoảng 4.000–8.000 lần gọi. → **Chạy thử 300 mẫu qua agy trước để đo quota/mẫu**, sau đó mới chọn: agy toàn bộ, agy một phần (ví dụ tập train), hay API Gemini/DeepSeek.

### Cập nhật 2026-10-17 khoảng 22:30: tầng 1 có diễn giải theo quy tắc (quyết định của người dùng)

- **Quyết định:** để tiết kiệm quota, tầng 1 dùng **diễn giải bằng quy tắc** (0 quota). LLM chỉ dùng ở tầng 2 để tổng hợp, nối ý và kết luận (một lần gọi mỗi mẫu, gom nhiều mẫu mỗi lần). Nếu quota không đủ cho cả 80 nghìn mẫu, tầng 1 vẫn là ground truth đầy đủ cho mọi mẫu.
- `scripts/interpretations.py`: bảng câu diễn giải theo (metric, direction), phủ khoảng 110 loại dữ kiện. Các họ tiền lệ (`hist_prec_*`, `precedent_*`, `hist_reaction_*`) diễn giải theo chiều tác động: '+' = "nghiêng về kịch bản vượt thị trường", '-' = kém, None = không rõ. Ràng buộc: không chứa con số (đã kiểm: không câu nào có chữ số), không khẳng định tương lai, không dựa vào nhãn. Các loại phổ biến có 2 cách nói, chọn theo md5(sample_id|metric). Đã kiểm: 69.172/69.172 dữ kiện tầng 1 có câu diễn giải.
- Số liệu lấy từ tin tức được diễn giải **trung tính** ("cần đối chiếu với kỳ báo cáo chính thức"), vì có thể thuộc kỳ khác với BCTC (ca PNJ 15/09/2026: tin ghi LNST 728 tỷ trong khi BCTC quý báo lỗ 739 tỷ).
- Token khi ghép đủ 5 đoạn tầng 1: p50 613, p95 816, p99 853.

- **Bổ sung phần chữ cho tầng 1** (người dùng hỏi "có đang bỏ sót dữ liệu?"). Đo được: giới hạn 4 dữ kiện/modality chỉ bỏ 2–11% số dữ kiện có mức nổi bật thuộc top 25%; mọi dữ kiện vẫn còn trong `facts_all_json`. Thiếu sót thật là **phần chữ**: tầng 1 chưa nói tin tức là gì, chưa có MD&A. Đã thêm:
  - Đoạn tin tức mở đầu bằng tối đa 2 câu sự kiện (`event_text` của v6: ≤ 3 bài, 5 phiên, đăng ≤ 14:15 ngày t; bài thứ hai bị bỏ nếu ≥ 50% con số đã có ở bài đầu) và cơ chế tác động của bài đầu (`sum_transmission_vi`). Có ở 40.482 mẫu.
  - Đoạn BCTC kết thúc bằng câu trích MD&A của v5 (70.610 mẫu). Chất lượng không đều (có đoạn chỉ là câu chung về quản trị rủi ro), nên để cuối đoạn và trích nguyên văn.
  - Dữ kiện số nào trùng con số với câu sự kiện thì bị bỏ.
  - Token khi ghép đủ 5 đoạn: p50 716, p95 1.063, p99 1.129.
- **Kiểm toán rò rỉ chạy lại lúc khoảng 22:40, sau khi thêm bảng lãi suất:** market đạt toàn bộ (làm hỏng dữ liệu sau t trên 30 mẫu → 0 mẫu thay đổi). bctc, esg, memory đạt. ohlcv/news chỉ còn hai cảnh báo đã xác định là không phải lỗi (câu nhiều số; crash do số tràn khi nhân ×1000; Claude tự kiểm 10 mẫu với ×1,5 → 0 thay đổi). → **Feature v7 của 5 modality (trừ ESG) coi như đã chốt.**
- **XONG (khoảng 23:15): module ngành `v7_feat_sector`** (8/8 test, đã đưa vào tầng 1 thành `gt_sector_vi`; bộ chọn `scripts/08_selector.py` → `gt_selected.parquet`: đủ 3 góc nhìn 97,0%, có ý ngược chiều 98,2%, không thiên theo nhãn; chi tiết trong `TANG1_QUY_TAC.md` mục 3.5 và 7). Mô tả ban đầu: (worker acc4, prompt `worker_prompts/w3_sector.md`): sức mạnh và xoay vòng ngành, thứ hạng trong ngành (giá + LNST), độ rộng thị trường, tin chung của ngành / tin xấu của doanh nghiệp cùng ngành, trí nhớ ngành. Sẽ thành đoạn thứ 6 của tầng 1. Sau đó: **bộ chọn dữ kiện** với quy tắc "3 góc nhìn" (hiện tại / quá khứ / xung quanh) + ≥ 1 ý ngược chiều, chọn theo `sal_pct` chứ không theo nhãn.
- Thêm quy tắc: tiền lệ có dưới 5 lần → diễn giải "chưa đủ tin cậy".
- **23:30:** sửa 3 lỗi phát hiện khi đọc ví dụ "nhìn xung quanh" (trí nhớ ngành đo phần hồi phục; `macro_daily` là log-return; Q1/2020 không có dữ kiện thị trường); test market 7/7, sector 8/8; tài liệu `GOC_NHIN_XUNG_QUANH.md`. **ESG contexts đã có** (`Data_BCTN_ESG/evidence_contexts.parquet` → `esg.esg_evidence_contexts_v32`). Còn nhiễu (khẩu hiệu, đoạn trùng) → khi làm đoạn ESG tầng 1 phải lọc bằng cờ chất lượng của `esg_evidence_clean` (acc6). **Việc tiếp theo: đoạn ESG tầng 1 (`gt_esg_vi`).**
- **23:50: đoạn ESG tầng 1 xong** (`gt_esg_vi`): ảnh chụp quản trị v6 + thay đổi so với năm trước + thông lệ mới + ≤ 2 trích dẫn đã lọc từ `esg_evidence_contexts_v32` (lấy từ `Data_BCTN_ESG/evidence_contexts.parquet`, đã thêm vào snapshot và DB). **Tầng 1 đủ 7 đoạn cho mọi modality.** Token khi ghép đủ 7 đoạn: p50 khoảng 1.020, p99 khoảng 1.534. Lỗi dữ liệu ESG mới phát hiện đã ghi vào phụ lục `reports/ESG_DATA_QUALITY.md`. Việc tiếp theo: chạy thử tầng 2 (300 mẫu, agy), chờ người dùng đồng ý. Kiểm tra cuối: `pytest tests` 57/57 đạt; kiểm toán độc lập (7 module): không module nào thay đổi khi làm hỏng dữ liệu sau t (ohlcv: 1 crash do số tràn, đã tự kiểm lại là không rò rỉ); "lỗi số" của ohlcv/news/sector là câu nhiều số (thứ hạng, số đếm) → chấp nhận.
- **18/10 khoảng 00:30: TẦNG 2, chạy thử 300 mẫu (người dùng đồng ý; quyết định không sửa lỗi dữ liệu ESG, chỉ ghi thành hạn chế).**
  - `scripts/10_l2_requests.py`: 300 mẫu chia đều nhãn × split (train/val/test), 30 lô × 10 mẫu → `data/work/l2_pilot/requests/`. Mỗi yêu cầu gồm mã, phiên, kịch bản theo nhãn, và 6 ý của bộ chọn (câu dữ kiện + diễn giải, góc nhìn, chiều).
  - Prompt: `worker_prompts/l2_writer.md`. Khung cố định gồm `[DỰ BÁO 5 PHIÊN: …]` + Luận điểm chính / Bằng chứng / Bối cảnh / Yếu tố ngược chiều / Kết luận, 120–220 từ. Ràng buộc: chỉ dùng số có trong dữ kiện, viết "sau tin" chứ không "do tin", không khẳng định tương lai, bắt buộc trung thực khi dữ kiện ngược nhãn.
  - Chạy: `scripts/11_l2_run.sh acc1 acc2 acc4 acc5 acc6` (chạy tiếp được nếu bị ngắt; đầu ra `data/work/l2_pilot/out/`, log `logs/runs.txt`).
  - Kiểm duyệt: `scripts/12_l2_audit.py` gồm C1 cấu trúc, C2 tiêu đề khớp nhãn, C3 con số thuộc dữ kiện, C4 không nhắc mã khác, C5 từ ngữ cấm, C6 độ dài; đo thêm độ trung thực. Đầu ra `reports/L2_PILOT.md`, `VI_DU_TANG2.md`.
  - **Lô thử đầu (acc5): 10/10 đạt mọi kiểm tra, 3 mẫu ngược nhãn đều được viết trung thực**. Ví dụ HAG 28/04/2025: "dữ liệu tại thời điểm dự báo chưa cho tín hiệu rõ ràng ủng hộ kịch bản giảm giá này". **Tốc độ: khoảng 13 phút / lô 10 mẫu / tài khoản.** Ước tính toàn bộ 79.676 mẫu ở tốc độ này với 5 tài khoản: khoảng 14 ngày chạy liên tục (chưa tính quota) → cần lô lớn hơn, hoặc API, hoặc chỉ chạy một phần (xem kết quả chạy thử).
- **18/10 khoảng 01:45: CHẠY TẦNG 2 TOÀN BỘ QUA ĐÊM (đang chạy, tách khỏi phiên Claude).**
  - Học từ bộ chạy News (`News/v2/.../run_shard_agy.py`): **model `gemini-3.8-flash-low`**, đọc JSON từ stdout, nhiều luồng mỗi tài khoản. Mỗi lô 10 mẫu mất khoảng 30 giây, so với khoảng 320 giây khi dùng model mặc định và để worker tự ghi file. Bộ chạy `scripts/13_l2_run_fast.py`: gọi qua `agy-as` (HOME/D-Bus/keyring riêng mỗi tài khoản); hạn cứng 240 giây/lời gọi, quá hạn thì **huỷ cả nhóm tiến trình và chia đôi lô** (10 → 5 → 3); hết hạn mức 5 giờ thì tài khoản đó ngủ tới giờ đặt lại; đọc `/usage` sau mỗi 20 lô của từng tài khoản và **dừng tài khoản khi còn dưới 30% hạn mức tuần**; chạy tiếp được nếu bị ngắt.
  - Độ trễ dao động phía máy chủ (p50 khoảng 35 giây, p90 khoảng 180 giây; cùng một lô lúc 32 giây, lúc quá 150 giây). Đây **không phải** do prompt.
  - **Quy tắc trung thực**: code tính cờ `nguoc_kich_ban` (đa số dữ kiện ngược nhãn); khi cờ bật, phần kết luận phải mở đầu bằng "Tín hiệu tại thời điểm dự báo phần lớn ngược với kịch bản này;". Khi chạy thử 300 mẫu: thừa nhận trái chiều 95,5% (trước khi có cờ khoảng 46%; model mặc định 87,8%). Ở bước hoàn thiện, code sẽ chèn câu này cho các mẫu còn thiếu. Kiểm duyệt C7 trong `12_l2_audit.py`. Prompt chuẩn: `worker_prompts/l2_writer.md` (= `l2_writer_strict_v1.md`).
  - Chạy thử Flash (300 mẫu, `data/work/l2_pilot/out_flash2`): C1–C6 đạt 97,0%; model mặc định (180 mẫu, `out/`) đạt 100%.
  - **Quota đo được**: khoảng **1% hạn mức tuần / 100 mẫu / tài khoản** (khoảng 4% hạn mức 5 giờ / 100 mẫu). → Tuần này, với sàn 30%, 5 tài khoản làm được **khoảng 30.000 mẫu**, rồi bộ chạy tự dừng. **Thứ tự ưu tiên: val → test → embargo → train** (`10_l2_requests.py --all` → `data/work/l2_full/requests_p/`, bỏ qua các mẫu đã xong).
  - Đầu ra: `data/work/l2_full/out/` (1.130 mẫu ngẫu nhiên từ lần chạy đầu) + `data/work/l2_full/out_p/` (lần chạy theo ưu tiên). Log: `data/work/l2_full/run_p.log`, `out_p/runs.tsv`. Xem tiến độ: `tail -f data/work/l2_full/run_p.log`. Dừng: `ps -eo pid,args | grep scripts/13_l2_run_fast.py` rồi `kill <pid>` (**đừng dùng `pkill -f`**: nó khớp cả dòng lệnh shell đang chạy). Sau đó huỷ các nhóm tiến trình agy còn sót.
  - **Việc tiếp theo (sau khi chạy xong):** (1) `12_l2_audit.py` trên `out` + `out_p`; (2) script hoàn thiện: chèn câu thừa nhận khi thiếu; mẫu trượt kiểm duyệt hoặc chưa chạy → dùng tầng 1 rút gọn (2–3 ý / modality) làm nhãn; (3) các mẫu train còn lại: chạy tiếp khi quota đặt lại (24/10), hoặc dùng API, hoặc giữ tầng 1 rút gọn; (4) ghép `finstar_gt.ground_truth_v7`.
- **02:20: bỏ chế độ `plan` (quyết định của người dùng).** `agy-ask` luôn gắn `--mode plan`, nên bộ chạy giờ gọi thẳng `agy-as accN -p … --model … --output-format text`, giống script News. Đo trên khoảng 2.200 mẫu mỗi chế độ: **có plan 1,58% hạn mức tuần và 5,48% hạn mức 5 giờ / 100 mẫu / tài khoản; không plan 0,45% và 1,41%** (rẻ hơn khoảng 3,5 lần). Tốc độ khoảng 9.000 mẫu/giờ. Chất lượng: lô thử 10/10 đạt C1–C7. Log của lần chạy này: `data/work/l2_full/run_p2.log`.
  - Dự báo với sàn 30%: còn khoảng 49% hạn mức tuần / 0,45% ≈ 10.900 mẫu / tài khoản → **tổng khoảng 58.000 / 79.676 mẫu tuần này** (val + test + embargo + khoảng 40.000 mẫu train), rồi bộ chạy tự dừng. Muốn xong nốt khoảng 21.000 mẫu còn lại: hạ `--min-weekly` xuống khoảng 12%, hoặc chờ đặt lại ngày 24/10 (acc3 cũng có hạn mức Gemini trở lại lúc 24/10 15:44). Người dùng quyết định sáng mai.
  - Thử Claude Sonnet 4.6 / GPT-OSS 120B qua agy (ngăn hạn mức riêng): ở chế độ plan chúng chỉ soạn kế hoạch, và 2 lô tốn 13% hạn mức tuần của ngăn Claude/GPT → bỏ. (Chưa thử lại khi không dùng plan.)
- **02:45: người dùng muốn chạy xong trong ngày 18/10 → hạ sàn quota xuống `--min-weekly 10`** (log `data/work/l2_full/run_p3.log`). Kiểm duyệt 7.660 lời giải thích đầu (`12_l2_audit.py data/work/l2_full/out data/work/l2_full/out_p --req data/work/l2_full/requests data/work/l2_full/requests_p --tag FULL` → `reports/L2_FULL.md`, `VI_DU_TANG2_FULL.md`): **đạt toàn bộ 98,0%**; C3 số liệu 99,7%; **C7 trung thực 100%** (2.211 mẫu ngược nhãn); trượt nhiều nhất là C5 (66 mẫu, chủ yếu từ "đảm bảo"). Đọc tay 3 mẫu ngẫu nhiên: lập luận bám dữ kiện, có ý ngược chiều, không bịa số. Kế hoạch cho khoảng 2% mẫu trượt: chạy lại một lần sau khi chạy xong; vẫn trượt thì dùng tầng 1 rút gọn.
- **03:00: thử ngăn hạn mức Claude/GPT của agy ở chế độ không plan** (người dùng cho phép dùng khi Gemini hết hạn mức), trên acc3, 1 lô mỗi model. `gpt-oss-120b-medium`: 171 giây, 1% hạn mức tuần/lô (khoảng 10%/100 mẫu), **đạt kiểm duyệt 80%**: bịa số ở 2/10 mẫu, lập luận lệch (lấy đợt giảm 2020 để nói "ngành đang chịu áp lực" ở năm 2022). `claude-sonnet-4-6`: 151 giây, **9%/lô** (khoảng 90%/100 mẫu), đạt 20% (quá dài). → **Không dùng**; chỉ chạy Gemini Flash Low (đạt 98%). Đầu ra thử: `data/work/l2_pilot/noplan_*`.
- **03:05: sự cố nghẽn và cách dọn tiến trình agy đúng.** Sau khi khởi động lại lúc 02:47, gần như mọi lời gọi đều quá hạn. Nguyên nhân: các lời gọi của bộ chạy cũ (đã dừng) vẫn sống. `agy-as` chạy agy bằng `exec`, nên **tên tiến trình là `agy`, không phải `agy-as`**, và tiến trình mồ côi được gắn cho **`systemd --user`, không phải PID 1**. Các lệnh dọn tìm theo tên "agy-as" đã bỏ sót 13 lời gọi treo 13–17 phút, chiếm chỗ trên mỗi tài khoản. Đã dọn; tốc độ hồi lại khoảng 6.000+ mẫu/giờ.
  - **Cách dừng bộ chạy đúng:** `kill <pid runner>` (lấy bằng `ps -eo pid,args | grep scripts/13_l2_run_fast.py`), RỒI dọn mọi agy còn lại: `ps -eo pid,etimes,args | awk '$3=="agy" && /flash-low/'` → `kill -9 -- -<pid>` (mỗi lời gọi là một nhóm tiến trình riêng). Kiểm tra lại cho đến khi không còn tiến trình `agy` nào cũ.
- **10:00: tiến độ và chuyển giao.**
  - Tầng 2 có 60.090 / 79.676 mẫu, tốc độ khoảng 7.400 mẫu/giờ, dự kiến xong khoảng 13:00.
  - Hạn mức tuần còn 36–41% mỗi tài khoản, dự kiến còn khoảng 20% khi xong.
  - Khoảng 20% số lời gọi bị quá hạn, nhưng đều được chia đôi lô và chạy lại.
  - Lúc mất mạng khoảng 03:30: không mất dữ liệu.
  - Đã chép bản đang làm sang minipc, `~/FPT_Capstone/Data_Folder/Data_GroundTruth/` (xem `CHUYEN_GIAO.md`).
  - **Phát hiện:** ở chế độ mặc định, agy vẫn dùng được công cụ. Thỉnh thoảng Gemini tự viết script hoặc file nháp vào thư mục làm việc (thư mục gốc GroundTruth): khoảng 340 file kiểu `solve_curr.py`, `drafts_*.json`, `scratch/`, `tests/test_data.json`, rải rác từ 01:20 đến nay. Đã kiểm tra: không file pipeline, tài liệu hay data nào bị sửa. Các file này không được chép sang minipc.
  - **10:15: bản chuyển giao đã gọn (người dùng yêu cầu).** `scripts/14_l2_pack.py` gộp các file lô thành `l2_requests.parquet` (79.676 dòng) và `l2_outputs.parquet` (61.160 dòng lúc gộp). Trên minipc đã xoá các thư mục lô `requests/`, `requests_p/`, `out/`, `out_p/`; thư mục `l2_pilot/` thành `l2_pilot.tar.gz`. Còn 139 file. **Đồng bộ lần cuối:** chạy `14_l2_pack.py`, rồi rsync với bộ lọc loại các thư mục lô (danh sách trong `CHUYEN_GIAO.md`).
  - Sau khi chạy xong: chuyển các file nháp vào một thư mục cách ly. Lần sau, chạy agy với `cwd` là một thư mục tạm riêng.
- **Ngôn ngữ (quyết định của người dùng, 17/10):** trước mắt **chỉ làm và train tiếng Việt**; sau này mới mở rộng sang tiếng Anh. Hiện chỉ News V2.2 có tiếng Anh (`sum_*_en`, `text_summary_en`). Khi cần tiếng Anh: thêm mẫu câu EN song song cho phrase và clause của tầng 1 (0 quota), còn bài báo thì chỉ dịch các ví dụ minh hoạ và tập đánh giá mù.

## 10. (ĐÃ XỬ LÝ, xem "Cập nhật 21:30" ở trên) Trạng thái khi tạm dừng lúc 17:45

Người dùng yêu cầu dừng hẳn. Mọi worker đã bị dừng giữa chừng (không còn tiến trình agy nào chạy). **Đợt 2 dừng dở**, nên code và file kết quả của một số module **không còn khớp nhau**. Không dùng `feat_*.parquet` trước khi làm lại các bước dưới đây.

| Module | Code | Kết quả `feat_*.parquet` | Việc cần làm |
|---|---|---|---|
| `ohlcv` | Bản đợt 1 (17:13); đợt 2 chưa bắt đầu | Đợt 1 (17:14), khớp code | Làm đợt 2: sửa câu đỉnh 52 tuần + `hist_*` (mục 7, bảng đợt 2) |
| `market` | **Sửa dở** (17:33): có thể đã sửa một phần lỗi rò rỉ mức nổi bật, chưa có `hist_*` | Đợt 1 (17:07), **cũ hơn code** | Đọc diff ý định trong file; **sửa xong lỗi rò rỉ mức nổi bật (VND_20260525)**; chạy lại module; phép kiểm cắt dữ liệu phải đạt; sau đó làm `hist_*` |
| `news` | **Sửa dở** (17:38): đã có `hist_record_*`, `hist_story_*`, câu tiền lệ mới ("11/27 lần…", "điểm %"); còn thiếu xu hướng tỷ lệ tin tiêu cực, "lần gần nhất có tin pháp lý", câu số liệu có ngày tin | Đợt 1 (17:10), **cũ hơn code** | Làm nốt các phần thiếu, chạy lại module và `tests/test_v7_news.py` |
| `bctc` | **Sửa dở** (17:40): đã có một phần `hist_*` | Ghi lại lúc 17:40, chưa ai kiểm tra | Chạy lại module và test; kiểm tra các mục đợt 2 (kỷ lục, điểm đảo chiều, YoY so với 8 quý, tiền lệ phản ứng sau BCTC) |
| `esg` | Đợt 1 xong | Đợt 1 | **Chờ** bạn ESG nạp `esg_evidence_contexts_v32` + view (dự kiến đêm 17/10); xem `reports/ESG_DATA_QUALITY.md` |
| `memory` | Xong phần lõi (Claude) | Khớp code, 3/3 test | Thêm trí nhớ thị trường và kỷ lục BCTC (có thể dùng lại `hist_*` của market/bctc) |
| Kiểm toán `audit/a2_v7_leak_audit.py` (acc1) | Có script (17:18); worker bị dừng khi đang chạy | Báo cáo `A2_V7_LEAK_AUDIT.md` **lỗi thời** (chỉ có bctc) | Sửa lỗi của bộ kiểm số (đọc "15,9%" thành "9%") và lỗi múi giờ ở phép thử làm hỏng dữ liệu tương lai; thêm module `memory`; chạy lại cho cả 6 module |

Tất cả file đều compile được (đã kiểm tra lúc 17:45). Prompt đợt 2 đầy đủ nằm ở mục 7 (bảng "Đợt 2"). Khi giao lại, nhắc worker: "file đã sửa dở, đọc hết rồi làm tiếp, không làm lại từ đầu".

**Quota worker:** acc3 hết quota tới khoảng 24/10. acc1, acc2, acc4, acc5, acc6 vẫn dùng được, nhưng nên chạy preflight trước khi giao việc.

**Thứ tự đề xuất cho session sau:**

1. Chạy `PYTHONPATH=scripts pytest -q tests` để biết hiện trạng.
2. Sửa xong `market` (lỗi rò rỉ là việc chặn).
3. Làm nốt `news` và `bctc`.
4. Làm đợt 2 cho `ohlcv`.
5. Chạy lại kiểm toán.
6. Làm ESG khi có bảng.
7. Làm bộ chọn dữ kiện (mục 8, bước 4).
8. Chạy thử LLM trên 300 mẫu, nhưng chỉ khi người dùng đồng ý và đã chọn DeepSeek hoặc Gemini.

## 11. Cách làm việc với môi trường

- **DB:** `ssh minipc` (key `~/.ssh/id_ed25519_minipc`). Chạy psql trên minipc sau khi nạp `~/FPT_Capstone/.env`. Không chép mật khẩu ra máy local (đã bị chặn và không cần). Snapshot bằng `scripts/00_snapshot.sh`. Nạp DB bằng `scripts/04_db_load.py <spec>.json` chạy trên minipc (spec trong `data/db_specs/`).
- **Python:** `~/miniconda3/envs/capstone/bin/python`, chạy với `PYTHONPATH=scripts` (có pandas, pyarrow, transformers, pytest; tokenizer `Qwen/Qwen2.5-1.5B`).
- **Worker:** `agy-ask accN "<prompt>" --mode accept-edits --cwd <GroundTruth> --max 3000`, chạy nền và song song. Prompt viết bằng tiếng Anh, tự chứa đủ thông tin, liệt kê đúng file được phép ghi. Mỗi worker một bộ file riêng.
