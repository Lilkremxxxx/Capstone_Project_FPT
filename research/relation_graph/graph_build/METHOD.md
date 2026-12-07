# Đồ thị quan hệ thực thể đúng thời điểm (PIT) cho 48 mã FinSTAR

Ngày dựng: 01/12/2026. Mã nguồn: `graph_build/code/`. Kết quả: `graph_build/out/`.
Mọi con số trong file này lấy từ lần chạy `code/build_graph.py` ngày 01/12/2026 (`out/build_stats.json`, `out/build_log.txt`).

Vài từ dùng nhiều lần:
- **Nút**: một "vật" có tên, ví dụ công ty, người, chủ đề, ngành, chỉ số vĩ mô.
- **Cạnh**: một đường nối hai nút, có loại (ví dụ `subsidiary_of` = "là công ty con của").
- **Đúng thời điểm (PIT)**: ngày T chỉ được dùng cạnh mà ngày T đã biết được (đã công bố).
- **Ảnh chụp (snapshot)**: tập cạnh còn hiệu lực ở một ngày.

---

## 1. Đồ thị gồm gì

**Cạnh** có 10 cột cố định: `src, dst, rel_type, source, evidence, valid_from, valid_to, value, confidence, pit_safe`.
- `valid_from` = ngày cạnh **bắt đầu biết được** (ngày công bố tài liệu), không phải ngày sự kiện xảy ra.
- `valid_to` = ngày cạnh thôi được báo cáo (rỗng = vẫn còn).
- `confidence`: `verified` (thiết kế cố định), `extracted` (đọc từ tài liệu), `statistical` (tính từ giá), `hypothesis` (giả thuyết).
- `pit_safe = true` chỉ khi `valid_from` là ngày công bố / ngày có dữ liệu thật.

**Nút** có các cột `id, name, type, ticker, in_universe, aliases`. Loại nút: `group` (mã trong 48 mã có ≥10 công ty con đọc được), `listed_company`, `unlisted_company`, `person`, `project_theme`, `sector`, `commodity_macro`.

**Hàm ảnh chụp** (`code/graph.py`):
```python
snapshot(date, edges=None, include_snapshot_only=False)
# trả về cạnh có pit_safe = true và valid_from <= date < valid_to (valid_to rỗng = còn hiệu lực)
# include_snapshot_only=True: thêm các cạnh pit_safe = false, CHỈ để hiển thị
```

### Số lượng (lần chạy cuối)

9.507 cạnh, 2.151 nút. Trong đó 9.132 cạnh `pit_safe = true` và 375 cạnh `false`.

| Nguồn (`source`) | Loại cạnh (`rel_type`) | Số cạnh | pit_safe | Độ tin |
|---|---|---:|---:|---|
| `bctc_notes` (thuyết minh BCTC) | `subsidiary_of` | 3.023 | 2.822 | extracted |
| `bctc_notes` | `associate_of` | 617 | 590 | extracted |
| `bctc_notes` | `invests_in` | 380 | 361 | extracted |
| `bctc_related_party` (bên liên quan) | `related_party_txn` | 529 | 505 | extracted |
| `bctc_related_party` ("X là công ty mẹ") | `subsidiary_of` | 24 | 24 | extracted |
| `ohlcv_excess_corr` | `co_moves_with` | 1.233 (312 cặp mã) | 1.233 | statistical |
| `macro_beta` (Brent, DXY, S&P 500, VN-Index) | `sensitive_to` | 1.936 | 1.936 | statistical |
| `macro_beta_gold_yahoo_NEW` (vàng, **nguồn mới**) | `sensitive_to` | 102 | 102 | statistical |
| `news_comention` | `co_mentioned_with` | 633 (105 cặp mã) | 633 | statistical |
| `news_keyword` | `mentions_theme` | 748 (93 đã khớp BCTC) | 748 | hypothesis / extracted |
| `news_keyword` | `supplies` | 1 | 1 | hypothesis |
| `stock_universe` | `in_sector` / `same_sector` | 48 / 129 | 177 | verified |
| `vietcap_profile_snapshot` | `major_shareholder_of` | 86 | 0 | extracted |
| `wikidata_snapshot` | `subsidiary_of` / `major_shareholder_of` | 15 / 3 | 0 | extracted |

Theo độ tin: extracted 4.770, statistical 3.904, hypothesis 656, verified 177.
Theo loại nút: unlisted_company 2.061, group 31, listed_company 17, person 17, project_theme 10, sector 10, commodity_macro 5.

---

## 2. Từng nguồn được dựng thế nào

### 2.1 Thuyết minh báo cáo tài chính (xương sống)

- **Đầu vào:** 1.226 file chữ OCR (`<MÃ>_output/full_text/*_full_text.md`), 48 mã, mỗi mã 20–26 quý (2020–Q2/2026). File được chép từ minipc về `raw/full_text/` (chỉ đọc minipc).
- **Ngày công bố:** bảng `FinSTAR_dataset/sources/bctc_filings.parquet`. Dùng cột `available_at`, đổi sang ngày giờ Việt Nam. Cột này đã áp luật 14:45 / phiên kế tiếp. 1.121/1.226 kỳ có ngày. 105 kỳ không có ngày: cạnh bắt đầu từ các kỳ này có `pit_safe = false`, `valid_from` tạm đặt = ngày cuối kỳ và ghi rõ trong `evidence`. **Không đoán ngày.**
- **Cách đọc (không dùng LLM):** Ollama không chạy trên PC1 (cổng 11434 và 11435 đều không trả lời), nên chỉ dùng luật và regex.
  1. Duyệt từng bảng markdown. Xếp loại bảng theo **tiêu đề gần nhất phía trên**: "công ty con" → `subsidiary_of`; "liên kết / liên doanh" → `associate_of`; "đầu tư góp vốn vào đơn vị khác" / "đầu tư dài hạn khác" → `invests_in`. Bảng không có tiêu đề (OCR làm mất trang tiêu đề, ví dụ Phụ lục 1 của VIC) thì: nếu gần một bảng sở hữu trước đó → nối tiếp bảng đó; nếu có cột giá gốc / số cổ phiếu → bảng đầu tư (≥20% là liên kết, <20% là đầu tư khác); còn lại → danh sách công ty con.
  2. Cột % được nhận theo **chữ ở tiêu đề cột**, không theo vị trí: VIC ghi "biểu quyết" rồi "lợi ích", HPG ghi ngược lại, MSN có hai cột lợi ích (cuối kỳ và đầu năm, lấy cuối kỳ). `value` = **tỷ lệ lợi ích** của tập đoàn. Tỷ lệ biểu quyết ghi trong `evidence`.
  3. Tên công ty = ô chữ nằm bên trái ô % đầu tiên. Bỏ cột STT.
  4. **Sửa lệch dòng do OCR:** nếu một dòng có % mà không có tên, thì % đó thuộc về dòng có tên ngay sau, và cứ thế dời xuống. Đã sửa 25 dòng. Kiểm tay trên PDF VIC Q2/2024 cho thấy cách sửa này đúng (mục 4).
  5. Bảng bên liên quan (có cột "mối quan hệ", hoặc ô như "Công ty mẹ", "Công ty liên kết", "Cùng tập đoàn") → `related_party_txn`, nhãn quan hệ ghi trong `evidence`. Câu "X là công ty mẹ của Công ty" và nhãn "Công ty mẹ" → `subsidiary_of` (nguồn `bctc_related_party`, không có %).
  6. Hiệu chỉnh sau kiểm tay: dòng "liên kết" có lợi ích <10% được đổi thành `invests_in` (hai lỗi đã thấy đều là đầu tư dài hạn khác bị mất tiêu đề).
- **Gộp tên:** chuẩn hóa tên (bỏ dấu, chữ thường, bỏ "Công ty CP / TNHH / MTV / CTCP…", bỏ chữ viết tắt trong ngoặc) rồi **so khớp chính xác** với bảng bí danh của 48 mã (`common.TICKER_ALIASES`). Không khớp kiểu "chứa chuỗi", nên "Vận hành Vincom Retail" hay "Vincom Retail Landmark 81" không bị gộp vào VRE. Riêng VinSpeed có hai cách viết ("CTCP ĐT&PT Đường sắt Cao tốc VinSpeed" và "VinSpeed") nên được gộp tay về `co:vinspeed`.
- **Từ quan sát theo kỳ thành cạnh có thời hạn:**
  - Một cạnh = một **chuỗi kỳ liên tiếp** mà cặp (công ty, tập đoàn) xuất hiện. Nếu tỷ lệ lợi ích đổi hơn 1 điểm %, mở cạnh mới (để snapshot năm 2023 không thấy số của năm 2026).
  - `valid_from` = `available_at` của kỳ đầu chuỗi. `valid_to` = `available_at` của kỳ **đầu tiên sau đó mà tên không còn** (không phải kỳ cuối có tên), để snapshot không bị hở giữa hai kỳ.
  - **Kỳ "đủ".** Kỳ "đủ" = số công ty con đọc được ≥ 90% số "Công ty có N công ty con" ghi **trong chính kỳ đó** (nếu không có số này thì so với kỳ **liền trước**, không bao giờ so với kỳ sau). Lý do: OCR hỏng cả trang ("(Lỗi OCR)"), và một kỳ hỏng có thể cắt hàng chục cạnh đúng cùng lúc.
  - **Luật kết thúc, không nhìn trước:** tên vắng ở một kỳ "đủ" → cạnh kết thúc ở ngày công bố kỳ đó. Tên vắng ở kỳ "không đủ" → chỉ kết thúc khi vắng 3 kỳ liên tiếp, và `valid_to` = ngày công bố kỳ vắng **thứ ba** (ngày mà việc kết thúc mới biết được). Nếu tên xuất hiện lại thì mở cạnh mới. Không luật nào cần đến kỳ công bố sau.

### 2.2 Cùng biến động giá (co-movement)

- **Đầu vào:** `Training_model/sources/Data_OHLC/ohlcv_daily.csv`, cột `return` (lợi suất ngày).
- **Lợi suất vượt trội** = lợi suất mã − trung vị lợi suất của 48 mã cùng ngày.
- **Ảnh chụp theo quý:** ngày chụp = phiên đầu tiên của mỗi quý. Tính tương quan trên **120 phiên ngay trước ngày chụp** (cửa sổ kết thúc ở T−1), cần ≥100 phiên có dữ liệu. 26 ảnh chụp, từ 01/07/2020 đến 01/10/2026.
- **Giữ cạnh mạnh:** mỗi mã giữ tối đa 3 mã có tương quan cao nhất, và chỉ khi tương quan ≥ 0,30. Với 120 quan sát, sai số chuẩn khi không có tương quan ≈ 1/√120 ≈ 0,09, nên 0,30 ≈ 3,3 lần sai số chuẩn.
- `valid_from` = ngày chụp, `valid_to` = ngày chụp kế tiếp, `value` = hệ số tương quan.

### 2.3 Độ nhạy với vĩ mô (beta)

- **Đầu vào:** `macro_series.csv` (Brent `brent_clean`, DXY, S&P 500, VN-Index). Dùng sẵn cột `avail_date` của file: chuỗi Mỹ ngày d có từ ngày d+1, VN-Index có ngay trong ngày.
- Với mỗi phiên VN, lợi suất của yếu tố vĩ mô = log(giá trị cuối cùng có `avail_date` ≤ phiên này) − log(giá trị cuối cùng có `avail_date` ≤ phiên trước). Vì vậy biến động đêm ở Mỹ được ghép với phiên VN hôm sau.
- Beta = hồi quy OLS lợi suất ngày của mã theo lợi suất yếu tố, 120 phiên trước ngày chụp, cùng lịch chụp theo quý như 2.2. **Chỉ giữ beta có |t| ≥ 2.**
- **Vàng (nguồn mới, có gắn nhãn):** không có chuỗi vàng trong dữ liệu dự án. Đã tải Yahoo `GC=F` bằng yfinance (2.010 dòng, 03/12/2018 → 27/11/2026, lưu ở `raw/gold_gcf_yahoo.csv`), áp cùng luật d+1 như chuỗi Mỹ. Cạnh vàng có `source = macro_beta_gold_yahoo_NEW`.

### 2.4 Tin tức: cùng được nhắc và chủ đề

- **Đầu vào:** `full_canonical_news_v2_4.parquet` (40.624 bài, bản trên PC1 trùng kích thước với bản trên minipc). Ngày của bài = `effective_trade_date` (đã áp mốc cắt 14:15).
- **Bộ lọc** (còn 23.403 bài): bỏ bài tổng hợp nhiều mã (`is_multi_ticker_digest`), bỏ `catalyst_type = market_wrap`, chỉ giữ `relevance_scope` ∈ {company_specific, multi_company, sector}, vai trò `subject` / `counterparty`, và bài nhắc ≤ 3 mã.
- **Luật nguyên văn:** mã khác trong `mentioned_tickers` (do Gemini trích, nằm trong `raw_llm_json`) chỉ được tính nếu **mã hoặc tên thương hiệu xuất hiện nguyên văn** trong tiêu đề / tóm tắt / nội dung. Luật này chặn trường hợp LLM "biết trước" quan hệ của tương lai. Kết quả: 2.147 cặp bài–mã.
- **`co_mentioned_with`:** cùng lịch chụp theo quý. Giá trị = số bài trong **365 ngày trước ngày chụp** (bài có ngày < ngày chụp). Chỉ giữ cặp có ≥ 3 bài. `evidence` ghi ngày bài đầu tiên và bài mới nhất (có URL).
- **`mentions_theme`:** 9 nút chủ đề / dự án, so khớp từ khóa có ranh giới từ: VinFast, VinSpeed, Vinpearl, Vinmec, Vinschool, VinCommerce/WinMart, đường sắt tốc độ cao, xe điện, thép ray, và dự án "đường sắt Hà Nội – Quảng Ninh/Hạ Long". **Không dùng "vincom" đứng một mình**, vì nó trúng cả VinCommerce của MSN. Ngưỡng ≥ 2 bài trong 365 ngày. Mặc định `hypothesis`. Cạnh được nâng lên `extracted` khi **BCTC đã công bố tới ngày đó** của chính mã này có một công ty mang tên chủ đề (công ty con, liên kết hoặc đầu tư khác): 93/748 cạnh.
- **HPG → dự án ĐS Hà Nội – Quảng Ninh (`supplies`, hypothesis):** bài ĐHCĐ Hòa Phát ngày 21/04/2026 (tinnhanhchungkhoan.vn) viết "Hòa Phát đang **chào bán** ray vào" tuyến này. Chỉ là chào hàng, chưa có hợp đồng, và bài không nói chủ đầu tư là phía Vin. Vì vậy cạnh trỏ vào nút dự án, không trỏ vào VIC.

### 2.5 Ngành

Lấy từ `Stock_universe.json` (10 nhóm). `in_sector` (mã → nút ngành) và `same_sector` (mỗi cặp mã cùng nhóm). Coi là cố định từ 01/01/2020, `pit_safe = true` theo lựa chọn thiết kế.

### 2.6 Nguồn chỉ có ảnh chụp hiện tại (pit_safe = false, chỉ để xem và đối chiếu)

- **Vietcap:** endpoint cổ đông `iq.vietcap.com.vn/.../company/{MÃ}/shareholder` (cùng User-Agent / Origin / Referer với crawler trong `BCTC_Crawler`). 48/48 mã trả dữ liệu, giữ 86 cổ đông ≥ 5%; cổ đông cá nhân thành nút `person`. Endpoint GraphQL cũ (`trading.vietcap.com.vn/data-mt/graphql`) trả về `{}`, và các đường dẫn `subsidiary` / `affiliate` / `sub-company` trả 404. Tổng cộng đã gọi 8 lần: 3 lần GraphQL, 5 lần các đường dẫn IQ (`shareholder`, `subsidiaries`, `subsidiary`, `affiliate`, `sub-company`). Chỉ `shareholder` dùng được; 7/8 lần không cho kết quả. Vì vậy **không có danh sách công ty con từ Vietcap**.
- **Wikidata:** một truy vấn SPARQL (P355 công ty con, P749 công ty mẹ, P127 chủ sở hữu) cho 30 tên công ty bằng tiếng Anh, nhận được 18 cạnh từ 9 thực thể. Không cạnh nào có ngày bắt đầu.
- `valid_from` của các cạnh này = ngày tải (01/12/2026). Chúng **không bao giờ** vào `snapshot()` mặc định.

### 2.7 Không làm

- Ban lãnh đạo chung (board interlock): bỏ qua (chuẩn hóa tên người quá nhiễu, không có endpoint ban lãnh đạo của Vietcap chạy được).
- LLM: bỏ qua vì Ollama không chạy.

---

## 3. Luật đúng thời điểm (PIT)

1. Cạnh BCTC: `valid_from` = `available_at` của kỳ báo cáo (giờ VN, đã gồm luật 14:45). Kỳ không có ngày → `pit_safe = false`.
2. Cạnh giá và vĩ mô: cửa sổ 120 phiên **kết thúc trước** ngày chụp. Chuỗi Mỹ dùng `avail_date` = d+1.
3. Cạnh tin: chỉ đếm bài có `effective_trade_date` < ngày chụp, trong cửa sổ 365 ngày. Giá trị (số bài) được tính lại ở mỗi ảnh chụp, nên ảnh chụp năm 2023 không thấy số bài của năm 2026.
4. Nguồn ảnh chụp hiện tại (Vietcap, Wikidata) luôn có `pit_safe = false`.
5. `snapshot(date)` chỉ trả cạnh có `valid_from ≤ date < valid_to`.
6. **Lưu ý khi dùng làm đầu vào mô hình:** một dòng trả về ở ngày T vẫn mang thông tin của tương lai ở hai chỗ. Thứ nhất là cột `valid_to`. Thứ hai là một phần `evidence` của cạnh BCTC: `... <file kỳ cuối> p.N` và `range a–b% over N filings`. Hai chỗ này chỉ dùng để hiển thị. Nếu đưa vào đặc trưng hoặc fact sheet của head 2, phải bỏ `valid_to` và cắt `evidence` ở dấu `...` / `range`.

---

## 4. Kết quả tự kiểm tra (`code/selfcheck.py`, đều PASS)

| # | Kiểm tra | Kết quả |
|---|---|---|
| 1 | VRE rời danh sách công ty con của VIC trong các kỳ 2024 | **PASS.** VRE là công ty con (lợi ích 60,20–60,33%) đến kỳ Q4/2023. Cạnh hết hạn ngày **02/05/2024** (ngày công bố BCTC Q1/2024). Không kỳ 2024 nào xếp VRE là công ty con. Q1/2024: VRE nằm ở bảng "đầu tư góp vốn vào đơn vị khác" (giá trị ghi sổ 9.545.415 triệu VND). Từ Q2/2024 (`valid_from` 04/09/2024): **công ty liên kết 18,82%**. |
| 2 | VinSpeed **không** phải công ty con của VIC | **PASS.** Không có cạnh `subsidiary_of` VinSpeed → VIC. VIC ghi VinSpeed ở mục 16.2 "đầu tư góp vốn vào đơn vị khác": 1.500.000 triệu VND (Q2/2025), 4.500.000 triệu VND (Q2/2026). Cạnh `invests_in` từ 04/09/2025, vẫn còn hiệu lực. |
| 3 | Tỷ lệ VIC sở hữu VHM nằm trong khoảng hợp lý | **PASS.** Các đoạn: 73,66% (Q1–Q3/2020), 72,33%, 73,60%, 69,34% (Q4/2021–Q3/2024), 73,51% (Q4/2024–Q4/2025), 72,07% (Q1–Q2/2026). Tất cả trong khoảng 66–75%. Vietcap hôm nay ghi 71,70%. |
| 4 | HPG–Vin (thép ray) vẫn là giả thuyết | **PASS.** Có đúng 1 cạnh `supplies` của HPG (21/04/2026, `hypothesis`). |
| 5 | Không cạnh pit_safe nào có `valid_from` sau ngày ảnh chụp chứa nó | **PASS** trên 27 ngày cuối quý (31/03/2020 → 30/09/2026). Mọi cửa sổ tương quan đều kết thúc trước `valid_from`. |
| 6 | Kiểm tay 20 cạnh công ty con / liên kết ngẫu nhiên trên PDF gốc | **17/20 đúng hoàn toàn (85%)**. 20/20 đúng cặp công ty và đúng %. 2 lỗi sai loại cạnh: VCB–MBB 4,35% và SBT–KCN Đặng Huỳnh 7,39% bị ghi là liên kết, thật ra là đầu tư dài hạn khác. 1 lỗi tên: HAH, OCR trộn chữ địa chỉ vào tên "CTCP Dịch vụ Tổng hợp Hải An" (quan hệ và % vẫn đúng). Mẫu được rút (seed 20261201) từ một bản dựng **trước** bốn thay đổi: luật "<10% thì không phải liên kết", luật kỳ đủ / kết thúc không nhìn trước, luật 3 kỳ vắng, và bí danh VinSpeed. Các thay đổi này chỉ đổi loại cạnh và ngày kết thúc, không đổi cặp công ty và % đã đọc. Sau khi thêm luật <10%, hai cạnh sai loại đã thành `invests_in`. Selfcheck #6 chỉ đọc lại file kết quả kiểm tay, không kiểm lại bản dựng hiện tại. Chi tiết từng dòng ở `out/handcheck_verdicts.csv`. |

Thêm 1 dòng kiểm tay có chủ đích: dòng VRE trong BCTC VIC Q2/2024. OCR đã dời % xuống một dòng (VRE nhận nhầm "49,00 | 24,81 | Sản xuất pin và ắc quy"). Trang PDF 36 ghi VRE 18,82 / 18,82. Sau khi sửa lệch dòng, VRE = 18,82% và V-G = 49/24,81%, cả hai **đúng**. Tác dụng phụ: dòng cuối (Aivicam 49,73%) bị bỏ.

Cách kiểm: `code/handcheck.py sample` rút mẫu, rồi chép 20 PDF từ `minipc:<MÃ>_raw/` về `raw/handcheck/pdf/`. `handcheck.py pages` (chạy bằng anaconda có pymupdf) xuất trang được trích dẫn thành PNG. Phần lớn PDF là bản quét không có lớp chữ, nên đã đọc bằng mắt từng ảnh.

**Độ phủ (recall) của bộ đọc công ty con:** so với câu "Công ty có N công ty con" ở 425 kỳ có câu này (bỏ số ≥500), tổng số đọc được (cắt tại N) / tổng N = **55,2%**. Kết quả rất khác nhau giữa các mã:
- Tốt (≈ 85–100%): VHM 0,96; VRE 1,00; CTG; GMD; VNM 0,85; VJC 0,84.
- VIC: 0,72.
- Kém: NVL 0,13; PLX 0,19; HAH 0,24.
- Bằng 0: ITA, PDR, PNJ, SHB. Danh sách của các mã này viết dạng gạch đầu dòng, không phải bảng.
- Vượt 1: FPT 4,6; BVH 8,3. Câu "N công ty con" ở đây chỉ đếm công ty con trực tiếp, còn bảng liệt kê cả gián tiếp.

5 mã không có cạnh công ty con / liên kết nào: DPM, LPB, PDR, PNJ, VCI. Số công ty con của VIC còn hiệu lực trong ảnh chụp so với số ghi trong BCTC đã công bố mới nhất:

| Ngày | VIC: trong ảnh chụp / BCTC ghi | VHM: trong ảnh chụp / BCTC ghi |
|---|---|---|
| 30/06/2021 | 117 / 102 | 33 / 33 |
| 30/06/2023 | 84 / 104 | 32 / 32 |
| 30/06/2024 | 98 / 112 | 38 / 38 |
| 30/06/2025 | 108 / 112 | 44 / 44 |
| 30/11/2026 | 121 / 118 | 44 / 44 |

Số lớn hơn số ghi (117 > 102, 121 > 118) vì cùng một công ty bị OCR viết khác nhau qua các kỳ, nên thành hai nút. Số nhỏ hơn (84 < 104, 98 < 112) là do OCR mất trang.

---

## 5. Ví dụ Vingroup (đọc từ đồ thị)

Trang tương tác: `out/vin_ego_2023-06-30.html` (80 nút, 257 cạnh, chỉ cạnh PIT) và `out/vin_ego_latest.html` (30/11/2026, 82 nút, 296 cạnh, có thêm cạnh ảnh chụp hiện tại vẽ nét đứt). VIC có hơn 100 công ty con, nên trang chỉ vẽ bản rút gọn: nút trong 48 mã, nút chủ đề / vĩ mô / ngành, công ty chưa niêm yết mang tên Vin, và 12 khoản nắm giữ có % cao nhất. `edges.parquet` vẫn giữ đủ mọi cạnh.

- **VIC → VHM:** công ty con, 69–74% suốt 2020–2026 (xem bảng trên). VHM tự ghi "Tập đoàn Vingroup – CTCP là công ty mẹ" trong mọi kỳ.
- **VIC → VRE:** công ty con 60,3% → (Q1/2024) chỉ còn là khoản đầu tư khác → (Q2/2024 trở đi) liên kết 18,82%. VRE thôi ghi "Vingroup là công ty mẹ" từ kỳ Q1/2024. Vietcap hôm nay: VIC giữ 18,37% VRE, Sado (`co:kinh_doanh_thuong_mai_sado`) giữ 40,50%. Đây là ví dụ rõ nhất vì sao **không được dùng ảnh chụp hiện tại cho quá khứ**.
- **VinSpeed:** chỉ là "đầu tư góp vốn vào đơn vị khác" của VIC từ Q2/2025. Vietcap hôm nay ghi chiều ngược lại: VinSpeed nắm 10,75% VIC (sở hữu chéo; `pit_safe = false`).
- **Vinpearl:** công ty con, lợi ích 100% → 97,98% → 99,95% → 98,01% → **85,55% từ 02/05/2024**. **Vinschool:** 100% → 79,53% (11/2022) → 61,43% (02/2024).
- **Cùng biến động giá:** ảnh chụp 03/04/2023: VHM–VIC 0,577; SAB–VIC 0,444; VIC–VNM 0,438. Ảnh chụp mới nhất 01/10/2026: VHM–VIC 0,709; VIC–VRE 0,422.
- **Beta với VN-Index:** VIC 0,73 (04/2023) → 1,93 (10/2026). Ở ảnh chụp mới nhất, 8 mã có beta vàng có |t| ≥ 2 (ví dụ PNJ 0,43).
- **Cùng được nhắc trên tin (365 ngày tới 01/10/2026):** VHM–VIC 128 bài, HPG–VIC 11, VIC–VRE 7.
- **Chủ đề (ảnh chụp 01/10/2026):** VIC–VinFast 180 bài (extracted, khớp công ty con VinFast trong BCTC), VIC–Vinpearl 91 (extracted), VIC–VinSpeed 88 (extracted, khớp khoản đầu tư VinSpeed trong BCTC; chỉ là `hypothesis` ở ảnh chụp 01/07/2025, trước khi BCTC Q2/2025 công bố), VIC–đường sắt tốc độ cao 117, VIC–xe điện 117, VIC–dự án ĐS Hà Nội–Quảng Ninh 52, HPG–thép ray 46, HPG–đường sắt tốc độ cao 26, MSN–VinCommerce 59.
- **Quan hệ giữa hai mã trong danh mục, từ BCTC:**
  - FRT là liên kết của FPT (46,53%).
  - TCB là liên kết của MSN (19,9–20%).
  - VCB đầu tư vào MBB (4,31% ở kỳ đầu, 4,35% ở Q4/2024).
  - VHM và VRE thuộc VIC (như trên).

---

## 6. Hạn chế

1. **OCR là nút thắt.** Bộ đọc chỉ phủ khoảng 55% số công ty con được khai, và rất lệch giữa các mã. Có trang ghi "(Lỗi OCR)". Tên viết khác nhau tạo nút trùng (VIC 121 so với 118 ở 30/11/2026). % chỉ là gần đúng: lần đối chiếu trước của dự án cho thấy số OCR chỉ khớp 67% ô. Vì vậy mọi cạnh BCTC đều để `extracted`, không để `verified`.
2. **Bộ đọc chỉ đọc bảng.** Danh sách viết bằng câu / gạch đầu dòng (PNJ, PDR, ITA, SHB) không được đọc. Thường chỉ có số "N công ty con" mà không có danh sách.
3. **Thiếu một nhãn loại nút.** Công ty niêm yết ngoài 48 mã (Vinpearl VPL, VinFast VFS) vẫn mang nhãn `unlisted_company`.
4. **`invests_in` thiếu %.** Khi bảng chỉ có giá trị ghi sổ, `value` để trống và số tiền nằm trong `evidence`.
5. **Còn một số lỗi loại cạnh.** Ví dụ một đoạn FRT `subsidiary_of` FPT 46,53% (Q3/2020–Q1/2021) có lẽ sai (FRT là liên kết của FPT). Kiểm tay cho thấy khoảng 10% cạnh sai loại trước khi sửa.
6. **Tin tức bị lệch do cách crawl.** Kho tin được crawl theo mã / tên thương hiệu, nên các cạnh tin chỉ là mức sàn. Tin chủ đề chỉ dựa vào so khớp từ khóa (chưa có LLM). Chủ đề "xe điện" và "đường sắt tốc độ cao" vẫn là `hypothesis`.
7. **Ngành là tĩnh** (chọn theo thiết kế).
8. **Vietcap / Wikidata chỉ là hiện tại.** Không có công ty con từ Vietcap. Wikidata chỉ có 9 thực thể khớp tên.
9. **Không làm board interlock và không dùng LLM** (Ollama không chạy).
10. **Không đo đóng góp vào dự báo (AUC).** Đồ thị chưa được đưa vào mô hình và chưa đụng vào bảng huấn luyện đã niêm phong.

---

## 7. Cách chạy lại

```bash
cd Final_Capstone/04_report/Research_Entity_Graph/graph_build
# venv riêng (dùng python của env finstar, thấy được pandas/pyarrow; chỉ cài thêm pyvis 0.3.2, yfinance 1.8.0)
C:/Users/NhatBang/.conda/envs/finstar/python.exe -m venv --system-site-packages .venv
.venv/Scripts/python.exe -m pip install pyvis yfinance
# chép OCR từ minipc (chỉ đọc):
#   ssh minipc 'cd ~/FPT_Capstone/Luu_tru/pc1_upload_20261026/BCTC_Crawler/BCTC_Done/Stock_universe && tar cf - */*_output/full_text/*.md' | tar xf - -C raw/full_text
.venv/Scripts/python.exe code/build_graph.py      # khoảng 2 phút; cuối cùng chạy selfcheck
.venv/Scripts/python.exe code/selfcheck.py        # chạy riêng phần kiểm tra
```

Các phản hồi HTTP (Vietcap, Wikidata, Yahoo vàng) được lưu đệm trong `raw/`, nên chạy lại không cần mạng.

| File | Nội dung |
|---|---|
| `code/common.py` | đường dẫn, schema, chuẩn hóa tên, bí danh 48 mã |
| `code/src_bctc.py` | đọc thuyết minh BCTC → cạnh có thời hạn |
| `code/src_market.py` | tương quan lợi suất vượt trội, beta vĩ mô, tải vàng |
| `code/src_news.py` | cùng được nhắc, chủ đề, cạnh chào hàng thép ray của HPG |
| `code/src_snapshot.py` | Vietcap (cổ đông), Wikidata |
| `code/graph.py` | `load()`, `snapshot()` |
| `code/viz.py` | 3 trang HTML (vis-network nhúng thẳng trong file; chỉ phần trang trí Bootstrap tải từ jsdelivr) |
| `code/selfcheck.py` | kiểm tra bằng assert |
| `code/handcheck.py` | rút mẫu kiểm tay, xuất trang PDF |
| `out/bctc_recall.csv` | số công ty con khai báo và số đọc được, theo từng kỳ |
