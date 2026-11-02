# 08. DB `fin_cap`: 4 module đầu vào nên xử lý thế nào (19/10 tối, xong)

**Task:** F2 trên board. **Câu hỏi của người dùng:** "đọc toàn bộ database fin_cap thì với các module schema 4 input thì nên xử lý như nào".

**Cách làm:**
- Kiểm kê toàn bộ 40 bảng/view, chỉ đọc (`set_session(readonly=True)`).
- Tổng hợp kết quả đã đo ở T0, B2, B3, F1. Không chạy LightGBM mới.
- Thêm 5 nhóm kiểm tra point-in-time (PIT), bỏ split test.
- Script nằm trong scratchpad của phiên: `db/inv.py` (kiểm kê), `db/pit.py` (PIT).

## 4 module = 4 schema

| Module | Schema, bảng chính | Đã vào GT/T1 thế nào |
|---|---|---|
| Thị trường | `finstar.ohlcv_daily` (81k × 45: OHLCV, sổ lệnh, khối ngoại, trần/sàn), `features_daily` (21), `features_explain` (12), `macro_daily` (47), `macro_series` (14 chuỗi), `macro_events` | `ohlcv_window` 60×5, tabular 8, macro 12. Phần còn lại vào `token_features_v1` (gói F1) và dữ kiện chữ |
| Tin tức | `news.news_articles` (20.764 × 102), `news_context` (4.070), `news_media_attention` (32.444), `news_embeddings` (39.397 × 768); các bảng `*_daily` là phần cập nhật hằng ngày | Dữ kiện chữ trong fact sheet, 17 cột `media_*`, id bài |
| BCTC | `bctc.train_ready_v5` (nguồn nhãn và vector số), `train_ready_meta` (scaler). **Không có bảng chỉ tiêu BCTC dạng số** | Metadata nộp báo cáo, `bctc_npat_yoy_pct`, dữ kiện chữ (`gt_bctc_vi`) |
| ESG | `esg.*_v32`: registry 283 báo cáo, canonical raw 75 cột, `daily_asof_strict/estimated` (76.001), evidence corpus 2.202 | 35 cột `esg_*` (lấy từ bảng strict), dữ kiện chữ |

- `finstar_gt` là đầu ra (GT).
- `public.*` là bản cũ, không dùng.
- `finstar.labels` có định nghĩa nhãn khác GT, không dùng.

## Kiểm tra PIT

**1. Thị trường: cửa sổ 5 phiên kết thúc ở phiên t** (tương quan của Δfeature với x[t] − x[t−5]):

| Đặc trưng | Kết thúc ở t | Kết thúc ở t−1 |
|---|---|---|
| obi5 | **1,000** | 0,18 |
| szr5 | **1,000** | 0,32 |
| hit_up5 / hit_dn5 | **1,000 / 1,000** | 0,09 / 0,12 |
| fnet5 | **0,72** | −0,05 |
| ret5 | **0,89** | 0,07 |

- Nhãn là `close[t+5]/close[t] − 1` (đã kiểm: chênh lệch trung vị 0,008). Như vậy cửa sổ đặc trưng (≤ t) và cửa sổ nhãn (> t) **không chồng nhau**: **không rò nhãn**.
- Sổ lệnh và khối ngoại dùng tổng của **cả phiên t**. Đây là **cùng quy ước** với `close`, `ret5` và `ohlcv_window`: cả GT giả định biết giá đóng cửa phiên t lúc 14:45 và vào lệnh ngay tại giá đó.
- Vì vậy tech_ob **không rò nhiều hơn** phần còn lại của dữ liệu. Q1 thu hẹp lại thành: nhà cung cấp có tổng sổ lệnh và khối ngoại ngay lúc 14:45 hay chỉ sau khi đóng cửa (cùng câu hỏi với giá đóng cửa).
- Luận văn phải ghi rõ giả định "vào lệnh tại giá đóng cửa phiên t". Giả định này hơi lạc quan.
- Độ phủ sổ lệnh và khối ngoại: 98–100% từ 2020 đến 2025.

**2. Tin tức: sạch.**
- Mốc cắt tin là 14:15 (`intraday_atc`) hoặc 08:45 (`pre_market_ato`), sớm hơn `prediction_at` 14:45.
- 0 bài được chọn và 0 bài trong `news_all_article_ids` có `publish_time` sau `prediction_at` (train và val).
- 0 bài bị cờ `is_suspected_intraday_lookahead`.

**3. BCTC:**
- 0 dòng có `bctc_available_at` sau `prediction_at`.
- **89% ngày công bố lấy theo `PROVIDER_CONSENSUS`** (độ chính xác tới ngày, không đối chiếu PDF); chỉ khoảng 4,5% đã kiểm bằng PDF chính thức.
- 4.241 dòng train không có BCTC (Q2). Tuổi BCTC trung vị 49–55 ngày.
- Số duy nhất có trong GT là `npat_yoy` (83% dòng).

**4. ESG:**
- GT trùng 100% với bảng **strict** (VERIFIED). Bảng estimated có thêm 3.365 dòng ước lượng theo hạn 110 ngày.
- 0 dòng có `effective_session` sau ngày dự báo.
- **Độ phủ lệch giữa các split: train 72% (42.930/59.889), val 100%.**
- Tuổi báo cáo trung vị 179 ngày ở train, 265 ngày ở val. Một năm chỉ đổi một lần, nên ESG gần như là hằng số theo mã.

**5. Macro:** đa số chuỗi trễ 1 ngày (`avail_date − obs_date`); VNINDEX và USDVND (NHNN) trễ 0 ngày; Brent (FRED) trễ 14 ngày. Không có gì bất thường.

## Đóng góp đã đo cho head 1 (nhắc lại)

| Module | Kết quả |
|---|---|
| Thị trường | T0b 0,112; luật biến động 0,097. tech_ob +0,014 AUC chiều, đạt 3/3 fold (giai đoạn 07). macro_new và foreign đạt 1/3. tech_long không giúp |
| Tin tức | T0c (chỉ chữ) 0,035. Embedding tin: ΔAUC ≈ 0 ở 3 fold (B3). media đạt 0/3 |
| BCTC | Nhóm bctc đạt 0/3 (F1). Không chỉ tiêu số nào qua được chọn lọc (rà soát BCTC trước đó: CFO luỹ kế, sai đơn vị, tóm tắt bịa) |
| ESG | Đạt 0/3, **làm xấu 2023** (ΔAUC −0,030*) |

## Khuyến nghị xử lý

| Module | Head 1 (dự báo) | Head 2 (giải thích) |
|---|---|---|
| **Thị trường** | **Là nguồn chính.** Dùng đặc trưng tương đối (bỏ giá trị mức), mã/ngành, + tech_ob khi Q1 xong. Đi qua LightGBM, rồi đưa xác suất **out-of-fold** vào T1 thành 1 soft token (stacking). Macro chỉ giữ dạng lợi suất/biến động; bắt buộc ablation "bỏ macro" (macro theo ngày, dễ học thuộc chế độ thị trường) | Dữ kiện giá, sổ lệnh, khối ngoại như hiện tại |
| **Tin tức** | **Không đưa vào head 1** (đã đo 3 lần, không có tín hiệu chiều). Không nạp embedding | **Giữ.** Đây là nguồn chính cho lời giải thích. Dữ liệu PIT sạch |
| **BCTC** | Không thêm. Q2: **giữ** 4.241 dòng kèm mask, không bỏ (bỏ thì lệch phân bố theo thời gian) | Giữ làm dữ kiện, nhưng qua bộ kiểm chứng (số phải bám fact sheet). Ghi rõ 89% ngày công bố là ước lượng của nhà cung cấp |
| **ESG** | **Bỏ khỏi head 1.** Gần hằng số theo mã, phủ lệch 72% → 100%, đã làm xấu 2023 | Giữ dữ kiện ESG có bằng chứng (`evidence_corpus`) cho lời giải thích |

## Kết luận
1. Bốn module đều đạt PIT so với `prediction_at`: tin tức, BCTC và ESG có mốc thời gian chặt; thị trường dùng dữ liệu phiên t, nhất quán với cách tính nhãn.
2. Chỉ module thị trường mang tín hiệu cho head 1. Ba module còn lại có giá trị cho **head 2** (giải thích có căn cứ), không phải cho dự báo. Cách chia này khớp với kiến trúc 2 head.
3. Q1 thu hẹp lại: tech_ob dùng phiên t giống giá đóng cửa. Nếu nhóm chấp nhận giả định "biết giá đóng cửa lúc 14:45" thì tech_ob dùng được.

## Giới hạn
- Kiểm tra PIT chỉ trả lời "đặc trưng có dùng phiên t không", không trả lời giờ nhà cung cấp thực sự công bố dữ liệu.
- Mức tăng của tech_ob trên val dựa nhiều vào `szr5`.
- ESG làm xấu chỉ ở 1 fold, không phải "ESG luôn có hại".
