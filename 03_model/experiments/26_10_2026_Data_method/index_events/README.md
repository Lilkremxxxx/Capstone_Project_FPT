# Lịch đổi rổ chỉ số / quỹ ETF (2020-01 → 2026-10)

Bảng `index_events.csv` ghi lại mỗi lần một chỉ số đổi thành phần: mã nào được thêm, bị loại, đổi tỷ trọng, và (nếu có) công ty chứng khoán ước tính quỹ ETF sẽ mua/bán bao nhiêu. Dùng làm đầu vào cho head-1 của FinSTAR (áp lực giá do quỹ ETF mua/bán).

Dữ liệu chốt ngày **26/10/2026**.

## Các file

| File | Nội dung |
|---|---|
| `index_events.csv` | Bảng chính, 2.102 dòng, xếp theo `announce_date` |
| `check_events.py` | Kiểm tra bảng bằng `assert` (chạy: `python check_events.py`) |
| `build/build_hose.py`, `build/parse_pdf.py` | Đọc thông báo chính thức của HOSE (`raw_hose/`) → `build/hose_rows.csv` |
| `build/merge.py` | Gộp dòng HOSE với dòng tìm từ báo (`raw_research/`) → `index_events.csv` |
| `raw_hose/` | Bản lưu thông báo HOSE: `list.tsv` (danh sách tin), `detail/` (nội dung tin), `txt/` (PDF đã chuyển sang chữ), `files.tsv` (link PDF gốc) |
| `raw_research/` | 3 file CSV tìm từ báo và báo cáo công ty chứng khoán (HOSE 2020–2021 + ước tính dòng tiền; FTSE; MarketVector) |

Chạy lại: `python build/build_hose.py` rồi `python build/merge.py raw_research/agent_hose_old.csv raw_research/agent_mvis.csv raw_research/agent_ftse.csv` rồi `python check_events.py`.

## Các cột

| Cột | Ý nghĩa |
|---|---|
| `index` | VN30, VNDiamond, VNFinLead, VNFinSelect, VN100, VNX50, FTSE Vietnam, FTSE Vietnam 30, MarketVector Vietnam Local |
| `review_period` | Kỳ xem xét. VN30/VN100: `2024H1` (tháng 1), `2024H2` (tháng 7), `2024Q2`/`2024Q4` (cập nhật tháng 4/10). Các chỉ số khác: quý của tháng công bố (`2024Q1` = tháng 1/3...). Thay đổi giữa kỳ: `adhoc-YYYY-MM` |
| `announce_date`, `announce_time` | Ngày, giờ (giờ Việt Nam) thị trường **biết** kết quả. Giờ trống = không biết giờ |
| `first_usable_date` | Ngày đầu tiên một feature được phép dùng sự kiện này (xem luật bên dưới) |
| `effective_date` | Ngày giao dịch đầu tiên với rổ mới |
| `ticker`, `in_universe` | Mã; `yes` nếu thuộc 48 mã trong `Stock_universe.json` |
| `action` | `add` (thêm), `delete` (loại), `weight_change` (đổi tỷ trọng / quỹ mua bán thêm), `reserve` (danh sách dự phòng VN30), `no_change` (kỳ này không đổi mã), `unknown` (không rõ, hoặc dự báo chưa được xác nhận) |
| `estimated_etf_flow`, `flow_pub_date` | Ước tính quỹ ETF mua/bán (cổ phiếu hoặc tỷ đồng) và ngày đăng ước tính đó. Nhiều ước tính nối bằng ` \| ` |
| `source_url`, `source_type` | Link nguồn; `official` (HOSE, FTSE, VanEck), `news` (báo), `broker` (báo cáo công ty chứng khoán) |
| `verified` | `yes` chỉ khi lấy thẳng từ nhà cung cấp chỉ số (HOSE, VanEck). Còn lại `no` |
| `note` | Giải thích, mâu thuẫn giữa các nguồn, giờ gốc của nguồn |

## Mức độ đầy đủ (kỳ có kết quả / tổng số kỳ)

"HOSE" = có danh sách chính thức; "báo" = chỉ có từ báo hoặc công ty chứng khoán.

| Chỉ số | Số kỳ | Từ HOSE / nguồn chính thức | Chỉ từ báo | Kỳ không tìm được |
|---|---|---|---|---|
| VN30 | 27 | 17 | 8 | 2020Q2, 2025Q2 (hai kỳ tháng 4 này không phải kỳ đổi rổ VN30) |
| VNDiamond | 28 | 18 | 6 | 2020Q1, 2020Q2, 2020Q3, 2026Q4 |
| VNFinLead | 28 | 18 | 8 | 2020Q2, 2026Q4 |
| VNFinSelect | 28 | 17 | 0 | 2020Q1 → 2022Q1 (9 kỳ), 2025Q2, 2026Q4 |
| FTSE Vietnam | 27 | 0 | 25 | 2026Q1, 2026Q2 (có ngày chính thức, chưa có mã) |
| FTSE Vietnam 30 | 27 | 0 | 8 | 19 kỳ; rổ này chỉ đổi mã tháng 3 và 9, nên các kỳ tháng 6/12 vốn không có thay đổi |
| MarketVector Vietnam Local | 27 | 1 | 26 | — (2020–2022 thật ra là MVIS Vietnam Index, xem bên dưới) |
| VN100 (thêm) | 18 | 17 | 0 | 2022H1 |
| VNX50 (thêm) | 19 | 18 | 0 | 2022Q1 |

Kỳ 2026Q4 của các chỉ số HOSE: HOSE chưa công bố tới ngày 26/10/2026 (HOSE vừa ban hành lại quy tắc chỉ số ngày 29/09/2026). Các dòng 2026Q4 hiện có chỉ là **dự báo** của công ty chứng khoán (`action=unknown`, note bắt đầu bằng `FORECAST`).

## Ngày công bố và ngày hiệu lực lấy thế nào

**Chỉ số HOSE từ 11/2021 (VN30, VN100, VNDiamond, VNFinLead, VNFinSelect, VNX50):**
- Lấy từ API của HOSE, mục "Các bộ chỉ số → Tin tức" (`api.hsx.vn/n/api/v1/1/news/cate?aliasCate=cac-bo-chi-so/tin-tuc`, 337 tin). Mỗi tin có file PDF danh sách mã.
- **Giờ công bố:** trường `postedDate` của HOSE là giờ Việt Nam nhưng lưu như giờ UTC. Vì vậy đọc nó như UTC, **không cộng thêm 7 giờ**. Đã kiểm tra: tin 2479382 có `postedDate` 15:05, còn trường `createdDate` (giờ UTC thật) của file đính kèm là 08:05 UTC = 15:05 giờ Việt Nam.
- **Ngày hiệu lực:** đọc từ nội dung tin ("có hiệu lực vào ngày …"). Hai kỳ không ghi (4/2024, 7/2024) thì lấy từ tin "áp dụng từ ngày …" đăng sau đó (06/05/2024, 05/08/2024).
- **Mã thêm/loại:** so danh sách kỳ này với kỳ trước. Thay đổi giữa kỳ (ví dụ DGC bị loại khỏi VN30 ngày 07/05/2026, BSR vào thay) được ghi thành dòng `adhoc-…` riêng, với ngày công bố riêng, và bị trừ ra khi so hai kỳ. Nhờ vậy thay đổi giữa kỳ không bị tính nhầm vào kỳ định kỳ.
- HOSE công bố khoảng **thứ Hai tuần 3 của tháng 1/4/7/10, thường từ 15:00 đến 18:30** (sau giờ đóng cửa). Ngày hiệu lực là **ngày giao dịch đầu tiên của tháng sau** (thường là thứ Hai; tháng 5 thì sau kỳ nghỉ 30/4–1/5, ví dụ 04/05/2022, 04/05/2023), nên quỹ ETF đổi rổ vào phiên trước đó. Riêng kỳ 4/2025, hiệu lực dời lên 28/04/2025 vì hệ thống KRX.

**Chỉ số HOSE 2020 – 01/2022:** API của HOSE không còn tin trước 11/2021, nên lấy từ báo (Vietstock, CafeF…). Giờ công bố là giờ đăng bài sớm nhất, nghĩa là HOSE công bố **trước hoặc đúng** giờ đó (note ghi "before …").

**FTSE Vietnam:** FTSE công bố vào thứ Sáu, khoảng 15:30–17:00 giờ Việt Nam (sau khi HOSE đóng cửa). Ngày hiệu lực là thứ Hai sau thứ Sáu tuần 3 của tháng 3/6/9/12. Danh sách mã của FTSE phải đăng nhập mới tải được, nên mã lấy từ báo và báo cáo công ty chứng khoán.

**FTSE Vietnam 30:** FTSE không công bố công khai thay đổi của rổ này. Mã được suy ra từ giao dịch của quỹ Fubon và báo cáo công ty chứng khoán. Không có ngày công bố chính thức: `announce_date` lấy ngày đăng bài ước tính, hoặc ngày hiệu lực nếu không có bài (lúc đó danh mục quỹ đã cho thấy rổ mới). Note ghi rõ cách lấy.

**MarketVector Vietnam Local (quỹ VanEck VNM):** công bố thứ Sáu sau giờ đóng cửa Mỹ, tức rạng sáng thứ Bảy giờ Việt Nam. Vì vậy `announce_date` là thứ Bảy. Hiệu lực là thứ Hai sau thứ Sáu tuần 3 của tháng 3/6/9/12. **Lưu ý:** trước ngày 20/03/2023 quỹ VNM theo MVIS Vietnam Index (có cả cổ phiếu niêm yết ở nước ngoài), không theo chỉ số Local. Các dòng 2020–2022 ghi thay đổi các mã Việt Nam của MVIS Vietnam Index (note bắt đầu bằng `PRE-2023`).

**Xtrackers FTSE Vietnam:** từ 14/10/2025 quỹ này chuyển sang theo STOXX Vietnam Total Market Liquid. Từ 2025Q4, thay đổi của FTSE Vietnam không còn kéo tiền của Xtrackers (chỉ còn Fubon).

## Luật chống lộ thông tin tương lai (leakage)

1. Feature của ngày **t** chỉ được dùng sự kiện có `announce_date ≤ t` **và** công bố **trước 14:45** ngày t (14:45 là giờ HOSE đóng cửa).
2. Đã tính sẵn ở cột `first_usable_date`:
   - Có giờ và giờ < 14:45 → dùng được ngay ngày công bố.
   - Giờ ≥ 14:45 **hoặc không biết giờ** → dùng từ ngày làm việc kế tiếp (cách an toàn).
   - Gần như mọi tin HOSE đăng sau 15:00, nên dùng từ hôm sau. Ngoại lệ (dùng được ngay trong ngày): đợt 18/04/2022 (14:22–14:28, VN30/VN100/VNDiamond/VNFinLead/VNFinSelect/VNX50 kỳ 2022Q2) và tin giữa kỳ 06/05/2022 14:25 (VN100).
   - Hạn chế: chỉ bỏ qua thứ Bảy, Chủ nhật, **chưa trừ ngày lễ Việt Nam**. Khi ghép vào dữ liệu, hãy đẩy tới phiên giao dịch gần nhất ≥ `first_usable_date` theo lịch giao dịch thật.
3. **Ước tính dòng tiền có ngày riêng.** Con số trong `estimated_etf_flow` chỉ dùng được từ `flow_pub_date` (cùng luật 14:45, coi như không biết giờ). Có 251 dòng mà ước tính được đăng **sau** ngày công bố kết quả. Có dòng là số quỹ đã giao dịch thật, đăng sau ngày hiệu lực; note ghi rõ ("published AFTER", "post-announcement").
4. **Dự báo chưa được xác nhận** (`action=unknown`, note `FORECAST NOT CONFIRMED` hoặc `FORECAST`): công ty chứng khoán dự báo mà kết quả thật khác, hoặc kết quả chưa công bố. `announce_date` của các dòng này là ngày đăng dự báo. Đây là thông tin thị trường đã biết lúc đó (giá có thể đã phản ứng), nhưng **không** phải sự kiện thật.
5. Không lấy `effective_date` làm ngày biết tin: ngày hiệu lực đến sau ngày công bố 2–3 tuần.

## Chỗ còn thiếu, đã biết

- **VNFinSelect 2020Q1 → 2022Q1:** không tìm được kết quả nào.
- **VNFinSelect 2025Q2:** HOSE mất tin tháng 4/2025 khi chuyển hệ thống. Ba mã DSE, NAB, TCI xuất hiện giữa danh sách 1/2025 và 7/2025 được ghi ở kỳ 2025Q3 (ngày công bố 21/07/2025). Cách này an toàn cho leakage nhưng có thể trễ khoảng 3 tháng.
- **Kỳ đầu tiên của HOSE API (1/2022):** không có danh sách kỳ trước để so. Kết quả lấy từ báo: VN30 không đổi mã, VNFinLead thêm VND, VNDiamond không đổi mã. Chưa có VNFinSelect, VN100, VNX50.
- **FTSE Vietnam / FTSE Vietnam 30:** toàn bộ mã là `verified=no`, vì file Excel của FTSE phải đăng nhập. Kỳ 2026Q3 chỉ có một nguồn báo, và có thể là đợt tái cấu trúc chỉ số chứ không phải kỳ xem xét thường.
- **MarketVector:** chỉ 2 dòng 2026Q3 được kiểm bằng danh mục VanEck. Các dòng khác lấy từ báo; trang marketvector.com chặn tải tự động.
- **weight_change chính thức:** chỉ có ở các thay đổi giữa kỳ (HOSE đăng bảng giới hạn tỷ trọng trước/sau). Thay đổi free-float và giới hạn tỷ trọng ở mỗi kỳ định kỳ **chưa** được tách ra, vì bảng PDF hay bị lệch cột khi đọc. Các dòng `weight_change` khác (khoảng 1.270 dòng) là ước tính của công ty chứng khoán về số cổ phiếu quỹ mua/bán thêm.
- **Danh sách dự phòng VN30:** kỳ 10/2024 chỉ đọc được 4/5 mã từ PDF.
- **MSCI:** chưa làm (không bắt buộc).
- Cùng một mã, cùng một kỳ có thể có nhiều dòng ước tính (mỗi công ty chứng khoán một dòng, hoặc bản dự báo rồi bản cập nhật). Muốn một con số mỗi mã thì giữ dòng có `flow_pub_date` sớm nhất mà vẫn ≤ t.

## Nguồn

- **HOSE (chính thức):** `api.hsx.vn` – tin mục `cac-bo-chi-so/tin-tuc` và file PDF ở `staticfile.hsx.vn`. Link PDF của từng kỳ nằm ở cột `source_url`.
- **FTSE Russell:** thông báo trên research.ftserussell.com (chỉ có ngày; danh sách mã phải đăng nhập). Thông báo của DWS về việc Xtrackers đổi chỉ số.
- **VanEck:** trang danh mục quỹ VNM (2026Q2–Q3).
- **Báo:** Vietstock, CafeF, VnEconomy, VnExpress, Tin nhanh chứng khoán, Nhà Đầu tư, Thị trường Tài chính Tiền tệ, Người Quan Sát, 24hmoney, Markettimes, Thời báo Tài chính, Diễn đàn Doanh nghiệp, Vietnamnews/Bizhub, Mekong ASEAN, theinvestor.vn.
- **Công ty chứng khoán (ước tính dòng tiền):** KBSV, SSI Research, BSC, VNDirect, MBS, PHS, DSC, ACBS, ABS, Mirae Asset, BVSC, VDSC, HSC, FPTS, Yuanta, MBKE.
