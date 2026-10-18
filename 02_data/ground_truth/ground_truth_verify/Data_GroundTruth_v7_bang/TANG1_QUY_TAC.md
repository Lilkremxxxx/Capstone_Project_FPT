# Ground truth tầng 1: chọn feature nào và viết thế nào

> Cập nhật 2026-10-17. Code: `scripts/06_layer1.py` (ghép đoạn), `scripts/interpretations.py` (câu diễn giải).
> Kết quả: `data/work/gt_layer1.parquet`. Ví dụ để đọc thử: `VI_DU_TANG1.md` (chạy lại bằng `scripts/07_layer1_examples.py`).

## 1. Tầng 1 là gì

Với mỗi mẫu (mã, phiên t), mỗi modality có **một đoạn thuyết minh tiếng Việt**, viết hoàn toàn bằng code (không dùng LLM, không tốn quota), chỉ dùng dữ liệu có trước 14:45 ngày t và **không dùng nhãn**.

| Cột | Modality | Số mẫu có đoạn (/79.676) |
|---|---|---|
| `gt_ohlcv_vi` | Diễn biến giá và kỹ thuật | 78.728 |
| `gt_market_vi` | Thị trường, vĩ mô và dòng tiền | 79.454 |
| `gt_news_vi` | Tin tức và truyền thông | 71.451 có dữ kiện; 40.482 có nội dung tin |
| `gt_bctc_vi` | Kết quả kinh doanh (BCTC) | 75.435 (70.610 có MD&A) |
| `gt_sector_vi` | Ngành và mặt bằng thị trường | 79.255 |
| `gt_memory_vi` | Bối cảnh lịch sử (biến cố quá khứ) | 44.179 (chỉ viết khi đáng nhắc) |
| `gt_esg_vi` | Quản trị và ESG (BCTN) | 62.444 có ảnh chụp quản trị; 35.627 có trích dẫn; 16.959 "chưa có BCTN đã xác minh" (chủ yếu 2020–2021) |

Ngoài ra: `facts_all_json` chứa **toàn bộ** dữ kiện của mẫu (kể cả dữ kiện không vào đoạn văn), cờ `in_layer1`, và `sal_pct` (mức nổi bật quy về cùng thang). Đây là đầu vào cho tầng 2.

## 2. Quy tắc chọn dữ kiện (áp dụng cho mọi modality)

1. Mỗi module sinh dữ kiện (`facts_<m>`) **chỉ khi đáng nói**: bất thường so với lịch sử của chính mã đó (`expanding_z`) hoặc là sự kiện hiếm (chạm trần/sàn, đỉnh/đáy mới, kỷ lục…). Ngưỡng cụ thể nằm trong code từng module `scripts/v7_feat_<m>.py`.
2. Đoạn văn lấy **tối đa 4 dữ kiện có mức nổi bật cao nhất** của modality đó.
3. **Bỏ câu lặp số:** một dữ kiện bị bỏ nếu mọi con số của nó đã xuất hiện trong câu trước (ví dụ ba câu cùng nói "-269,1%").
4. Mỗi dữ kiện = câu dữ kiện + **câu diễn giải theo quy tắc** (`interpretations.py`): không chứa con số, không khẳng định tương lai, không dựa vào nhãn; loại phổ biến có 2 cách nói, chọn cố định theo mẫu.
5. **Mức nổi bật quy về cùng thang** (`sal_pct`): phân vị trong từng module, tính trên tập **train**. Dùng cho tầng 2 khi chọn dữ kiện xuyên modality.

Đo được (20.000 mẫu): giới hạn 4 dữ kiện chỉ bỏ 2–5% dữ kiện thuộc top 25% nổi bật ở OHLCV, thị trường, tin tức, và 11% ở BCTC.

## 3. Feature được dùng, theo modality

### 3.1 Diễn biến giá và kỹ thuật (`v7_feat_ohlcv.py`)

| Nhóm | Dữ kiện (metric) | Câu mẫu → diễn giải |
|---|---|---|
| Hành động giá | `ret_ref`, `ceiling_hit`, `floor_hit`, `limit_hit_up5/dn5`, `gap_open`, `streak` | "Tăng kịch trần phiên hôm nay" → "lực cầu rất mạnh, bên bán gần như vắng mặt" |
| Biến động, khối lượng | `vol20_high/low`, `bbw_expansion/squeeze`, `vol_spike`, `obv_bull_div/bear_div` | "Khối lượng gấp 2,4 lần trung bình 20 phiên khi giá tăng" → "dòng tiền vào mạnh xác nhận đà tăng" |
| Xu hướng, động lượng | `ret20_momentum`, `ma_gap`, `ma_golden_cross/death_cross`, `macd_cross_up/dn`, `rsi_overbought/oversold` | "RSI(14) chạm ngưỡng quá mua tại 91,8" → "đà tăng đã nóng, rủi ro điều chỉnh ngắn hạn tăng lên" |
| Lịch sử giá | `hi252`, `lo252`, `new_hi252/lo252`, `rebound_3y_trough`, `dd_peak756`, `hist_close/vol/ret20_high/low_since`, `hist_excess_1y/3y` | "Phục hồi 20,6% từ đáy 3 năm (12/02/2025) sau khi giảm 51,8% từ đỉnh 04/2022" |
| Tiền lệ kỹ thuật | `hist_prec_*` (RSI, đỉnh/đáy 52 tuần, khối lượng ×3, chạm trần/sàn, Bollinger đáy 1 năm) | "74 lần trước RSI vượt 70, cổ phiếu vượt thị trường ở 43 lần" → "tiền lệ nghiêng về kịch bản vượt thị trường" |

### 3.2 Thị trường, vĩ mô và dòng tiền (`v7_feat_market.py`)

| Nhóm | Dữ kiện | Câu mẫu |
|---|---|---|
| Thị trường chung | `vni_ret5`, `vni_ret20`, `vni_dd252` | "VN-Index đang ở vùng đỉnh 1 năm" |
| So với thị trường / ngành | `rs20_market`, `rs20_sector`, `beta60_context` | "Lợi suất 20 phiên cao hơn VN-Index 15,4 điểm %" |
| Vĩ mô | `fx_ret20` (USD/VND), `usd_ret20` (DXY), `brent_ret20`, `spx_ret5`, `petrol_chg_last` | "Chỉ số DXY giảm 4,6% trong 20 phiên" → "đồng USD suy yếu, giảm áp lực tỷ giá" |
| Lãi suất điều hành | `policy_rate_refi`, `hist_policy_sessions` (nguồn `finstar_gt.sbv_policy_rate_events`) | "NHNN vừa tăng lãi suất tái cấp vốn lên 6,0% (hiệu lực 25/10/2022)" |
| Khối ngoại | `foreign_net_val5/20_pct`, `foreign_ownership_chg20_pct`, `foreign_room_pct` | "Khối ngoại mua ròng 5 phiên +18,4% giá trị khớp lệnh" |
| Lịch sử thị trường | `hist_regime_memory`, `hist_crisis_behavior` | "Lần gần nhất VN-Index giảm sâu tương tự là 03/2020, cổ phiếu kém thị trường 13,4 điểm %" |

### 3.3 Tin tức và truyền thông (`v7_feat_news.py` + nội dung tin của v6)

| Nhóm | Dữ kiện | Câu mẫu |
|---|---|---|
| **Nội dung tin** (đặt đầu đoạn) | tối đa 2 câu sự kiện (`event_text`) + cơ chế tác động của bài đầu (`sum_transmission_vi`) | "Tin ngày 10/03/2025: Vingroup công bố KQKD năm 2024 kỷ lục…" |
| Xúc tác | `dominant_catalyst`, `context_news_count` | "Xúc tác chủ đạo 5 phiên là Kết quả kinh doanh (tích cực)" |
| Độ bùng nổ truyền thông | `news_volume_burst`, `unique_sources_count`, `max_cluster_size`, `news_velocity_60m`, `hist_media_record` | "Số tin 5 phiên gấp 2,7 lần mức bình thường" |
| Chủ đề / sắc thái | `hist_story_persistence`, `hist_tone_trend` | "Chủ đề thay đổi sở hữu xuất hiện ở 26 phiên trong 3 tháng" |
| Lịch sử tin | `hist_last_legal_penalty`, `hist_last_management_change`, `hist_last_debt` | "Lần gần nhất có tin pháp lý: 09/2022" |
| Tiền lệ | `precedent_beat_share`, `precedent_median_excess` | "11/27 lần trước có tin KQKD, cổ phiếu vượt thị trường…" |
| Số liệu trong tin | `*_vnd_adj`, cổ tức, khối lượng, tỷ lệ sở hữu | "Tin ngày 31/10/2024: LNST 5.251 tỷ đồng" → diễn giải **trung tính** |
| Giá động mà không có tin | `silent_move` | bị bỏ nếu đoạn đã có câu sự kiện (tránh mâu thuẫn) |

### 3.4 Kết quả kinh doanh (`v7_feat_bctc.py`, số liệu kiểm toán của team BCTC)

| Nhóm | Dữ kiện | Câu mẫu |
|---|---|---|
| Tăng trưởng | `revenue_yoy`, `npat_yoy`, `npat_streak` | "Chuỗi 3 quý liên tiếp LNST tăng trưởng âm YoY" |
| Biên, dòng tiền | `gross_margin`, `gross_margin_change`, `ocf`, `ocf_profit_divergence` | "LCTT kinh doanh quý -2.800 tỷ, phân kỳ so với lợi nhuận" |
| Ngân hàng | `credit_growth(_change)`, `npl_ratio(_change)`, `casa(_change)` | "Tỷ lệ nợ xấu tăng 0,5 điểm % so với quý trước" |
| Kỷ lục, bước ngoặt | `hist_record_revenue/npat`, `hist_turning_point(_yoy)`, `hist_npat_yoy_vs_range` | "Lần đầu báo lỗ (-739 tỷ) sau 17 quý có lãi liên tiếp" |
| Tiền lệ sau công bố | `hist_reaction_precedent/recent/median` | "Ở 18 lần công bố BCTC trước, cổ phiếu vượt thị trường 5 lần trong 5 phiên sau" |
| **MD&A** (cuối đoạn) | câu trích giải trình của Ban Giám đốc | trích nguyên văn, không diễn giải |

### 3.5 Ngành và mặt bằng thị trường (`v7_feat_sector.py`, thêm 17/10)

7 nhóm ngành hiệu lực (đếm theo mã, ngành < 4 mã gộp theo nhóm lớn): ngân hàng 12, bất động sản 10, tiêu dùng 5, công nghệ-bán lẻ 4, dầu khí 4, tài chính khác 4, phi tài chính khác 9.

| Nhóm | Dữ kiện | Câu mẫu → diễn giải |
|---|---|---|
| Sức mạnh, xoay vòng ngành | `sec_momentum_rank`, `sec_excess20` | "Nhóm bất động sản giảm 38,2% trong 20 phiên, yếu nhất trong 7 nhóm ngành" → "nhóm ngành đang bị dòng tiền rời bỏ" |
| Vị trí trong ngành | `stock_sec_ret20_rank`, `stock_sec_npat_rank` | "Tăng trưởng LNST đứng thứ 10/10 trong nhóm bất động sản" |
| Độ rộng thị trường | `breadth_above_ma20`, `breadth_pos_ret20` | "Chỉ 6/48 mã nằm trên MA20, thị trường suy yếu trên diện rộng" |
| Tin cả ngành | `sec_peer_news_count`, `sec_peer_negative_news`, `sec_peer_negative_legal` | "Doanh nghiệp cùng ngành KBC vừa có thông tin tiêu cực" |
| Trí nhớ ngành | `sec_memory_last_drawdown` | "Trong đợt nhóm ngân hàng giảm sâu 10/2022, cổ phiếu giảm ít hơn trung vị ngành 9,8 điểm %" |

Hạn chế: nhóm "phi tài chính khác" (9 mã) gồm nhiều ngành khác nhau, nên so sánh trong nhóm này ít ý nghĩa.

### 3.6 Quản trị và ESG (`v7_feat_esg.py` + `esg_extras` trong `06_layer1.py`, thêm 17/10 khuya)

Báo cáo dùng cho mỗi mẫu là BCTN **đã xác minh ngày công bố** mới nhất có `effective_session` ≤ t (ánh xạ của v6).

| Phần của đoạn | Nguồn | Ví dụ |
|---|---|---|
| Ảnh chụp quản trị (đầu đoạn) | Trụ cột ESG của v6 (đã kiểm định) | "Báo cáo thường niên năm 2023 (hiệu lực từ phiên 12/04/2024): HĐQT 10 thành viên; tỷ lệ thành viên HĐQT độc lập 20,0%… Thông lệ công bố: áp dụng chuẩn GRI, gắn với mục tiêu SDGs" |
| Thay đổi so với năm trước | `delta_independent_board_ratio`, `delta_female_board_ratio`, `delta_board_size` (chỉ khi thay đổi 2–4 thành viên; ≥ 5 coi là lỗi trích xuất) | "Tỷ lệ thành viên HĐQT độc lập tăng 14,5 điểm % so với báo cáo năm trước, HĐQT độc lập hơn…" |
| Thông lệ mới, độ mới | `new_has_*`, `report_freshness` | "Báo cáo thường niên năm nay lần đầu ghi nhận: gắn với mục tiêu SDGs" |
| Trích dẫn (cuối đoạn, tối đa 2) | `esg_evidence_contexts_v32` → chỉ giữ đoạn `usable` (`esg_evidence_clean`), bỏ trùng, bỏ mục lục / lý lịch / nhiều số / câu cắt dở (`junk_quote`), cắt ở cuối câu ≤ 220 ký tự | "Trích BCTN 2023 (tr. 79): «Ngoài ra, MB thực hiện quy chiếu tới 17 mục tiêu phát triển bền vững của Liên hợp quốc…»" |

Trích dẫn từ corpus thô (`quote_*` của `feat_esg`) **không** được dùng. Lỗi dữ liệu ESG phát hiện thêm: xem `reports/ESG_DATA_QUALITY.md` phụ lục.

### 3.7 Bối cảnh lịch sử (`v7_memory.py`)

Biến cố quá khứ đã kết thúc trước t: tin pháp lý, nhân sự, nợ, M&A… kèm phản ứng giá đo bằng **excess so với thị trường** (≥ 15 điểm %), hoặc sập/tăng vọt không rõ tin (≥ 25 điểm %). Tối đa 2 ký ức, ưu tiên biến cố tiêu cực và biến cố cùng loại với tin hiện tại. Câu viết "**sau** tin X", không viết "**do** tin X". Ví dụ: "PNJ từng kém thị trường 40,9 điểm % trong 20 phiên sau tin pháp lý/xử phạt (07/2026), đến nay chưa lấy lại mức giá trước sự kiện".

## 4. Những gì KHÔNG đưa vào tầng 1 (và vì sao)

| Không đưa | Lý do |
|---|---|
| Dữ kiện xếp sau vị trí 4 của modality | Tránh dài dòng; vẫn còn trong `facts_all_json` cho tầng 2 |
| Các cột `f_*` trung gian (z-score, số đếm, cờ) | Là nguyên liệu tính ra dữ kiện, không phải thông tin riêng; model vẫn nhận số qua vector đầu vào |
| Bài tin thứ 3 trở đi; bài thứ 2 nếu ≥ 50% con số trùng bài đầu | Lặp nội dung |
| `financial_mechanism`, `grounded_evidence` của tin | Trùng nội dung với `sum_transmission_vi` |
| Nhãn, `excess_return_5d` của chính mẫu | Tầng 1 không được biết kết quả |

## 5. Lỗi đã sửa khi đọc ví dụ (17/10)

- Số liệu báo chí được diễn giải trung tính (PNJ: tin ghi LNST 728 tỷ trong khi BCTC quý lỗ 739 tỷ, vì khác kỳ).
- "Biến động mạnh nhưng không có tin" bị bỏ khi đoạn đã có câu sự kiện (NVL 15/11/2022).
- Ký ức tăng vọt: "từng có những nhịp tăng vượt trội thị trường", không viết "trong bối cảnh tương tự".
- Lãi suất giữ nguyên ≤ 60 phiên: "vừa được điều chỉnh gần đây" (trước đó ghi "ổn định trong thời gian dài" cả khi mới 22 phiên).
- `ma_gap` khi chỉ có MA20: diễn giải chung "xu hướng giá đang tích cực/tiêu cực".
- **Tiền lệ có dưới 5 lần quá khứ** (ví dụ VIC 05/2020: "0/1 lần trước có tin KQKD…") được diễn giải là "số lần còn ít nên tiền lệ chưa đủ tin cậy", không suy ra xu hướng (`MIN_PRECEDENTS` trong `interpretations.py`).

- Trí nhớ ngành đo cú giảm (không đo phần hồi phục); `macro_daily` là log-return → đổi sang % thường; Q1/2020 dùng thang tiên nghiệm cho mức nổi bật vĩ mô. Chi tiết: `GOC_NHIN_XUNG_QUANH.md` mục 6.

## 5b. Cách "nhìn quá khứ" khi lịch sử dài dần

Mọi dữ kiện lịch sử được tính bằng **bộ đếm cộng dồn theo thời gian**: mỗi (mã, loại sự kiện) có một bộ đếm. Bộ đếm chỉ tăng khi một sự kiện đã biết kết quả (cửa sổ 5 phiên sau nó đã đóng, `LABEL_KNOWN_AFTER`). Ngày t chỉ đọc giá trị hiện tại của bộ đếm, không quét lại lịch sử, nên mẫu năm 2026 tính nhanh như mẫu năm 2020. Câu văn luôn là bản tóm tắt ("x/y lần…, gần nhất ngày…"), nên độ dài không tăng theo lượng lịch sử. Ví dụ tiền lệ "tin KQKD" của VIC: 0/1 lần (05/2020) → 2/9 (02/2022) → 11/27 (03/2025) → 24/40 (01/2026).

## 6. Điểm còn cần để ý

- Câu dữ kiện còn thuật ngữ "z-score" (biến động 20 phiên, Bollinger). Nên đổi thành lời thường khi rảnh.
- Khối ngoại ròng có lúc > 100% giá trị khớp lệnh (ví dụ NVL 11/2022: +101,6%), do giao dịch thoả thuận nằm ngoài giá trị khớp lệnh. Không sai, nhưng dễ gây thắc mắc.
- Ghép đủ 5 đoạn dài p50 716, p99 1.129 token. Nếu dùng thẳng tầng 1 làm nhãn để train (khi thiếu quota cho tầng 2) nên rút còn 2–3 dữ kiện mỗi modality.

## 7. Bộ chọn dữ kiện cho tầng 2 (`scripts/08_selector.py` → `data/work/gt_selected.parquet`)

Chọn 4–6 ý mà lời giải thích cuối cùng sẽ nói, **không nhìn nhãn**:

1. **Ba góc nhìn của chuyên gia:** *hiện tại* (công ty hôm nay), *quá khứ* (lịch sử, tiền lệ, ký ức: metric `hist_*`, `precedent*`, memory, đỉnh/đáy, phục hồi), *xung quanh* (ngành, thị trường, vĩ mô). Mỗi góc nhìn lấy ý nổi bật nhất nếu `sal_pct` ≥ 0,5.
2. Lấp đến 6 ý theo `sal_pct`, tối đa 2 ý mỗi modality, bỏ ý lặp số.
3. **Ý ngược chiều:** nếu mọi ý có hướng đều cùng chiều mà tồn tại ý ngược chiều (`sal_pct` ≥ 0,3), ý đó thay ý yếu nhất không thuộc diện bắt buộc.
4. Nội dung tin (`news_event`, kèm cơ chế tác động) và MD&A (`bctc_mda`) cũng là dữ kiện chọn được. Vì không có z-score, chúng nhận `sal_pct` cố định: tin thứ nhất 0,95, tin thứ hai 0,85, MD&A 0,6.

Kết quả trước khi có module ngành: xung quanh 71,3%, đủ 3 góc 70,5%, có ý ngược chiều 94,8%.
**Sau khi thêm module ngành và sửa 3 lỗi (bản hiện tại):** hiện tại 98,5%, quá khứ 99,3%, **xung quanh 99,1%**; **đủ 3 góc 97,1%**; có ý ngược chiều 98,4%; trung bình 5,96 ý/mẫu. **Kiểm tra không thiên theo nhãn:** tỷ lệ ý "+" được chọn là 57,3% / 56,5% / 56,3% cho UP / FLAT / DOWN.

Độ dài khi ghép đủ 6 đoạn tầng 1: p50 865, p99 1.287 token. Đây là đầu vào cho tầng 2; tầng 2 cô đọng lại theo các ý đã chọn.
