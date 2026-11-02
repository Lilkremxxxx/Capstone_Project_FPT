# FinSTAR: kiểm tra dữ liệu hiện có cho 26 biểu đồ (A1–E3)

Phiên bản 2. Thay thế bản 1. Ngày kiểm tra 2026-10-20, dữ liệu tới phiên 19/10 (bảng ngày) và 14:45 20/10 (nến 1 phút).

## 0. Tình trạng hiện tại và các sửa so với bản 1

**Lỗi đang xảy ra trên web (cần duyệt trước khi làm gì tiếp).** Từ khoảng 18:21 ngày 20/10, các endpoint đọc schema `finstar` trả lỗi 500 (`permission denied for schema finstar`), đã kiểm với `/market/overview`, `/market/stocks/FPT`, `/market/foreign-flow`. Nguyên nhân quan sát được: pipeline hằng ngày (`finstar/pg_import.py`) tạo lại schema `finstar` rồi đổi tên; chủ sở hữu hiện là `cloud`, ACL trống, nên role `fin_read` mất `USAGE` và `SELECT`. Schema `finstar_gt` và `news` vẫn đọc được. Chưa xác minh riêng các endpoint khác dùng `finstar` (ohlcv, quotes, events, macro).

Đề xuất khắc phục (chưa chạy, cần duyệt, vì đổi quyền DB):

```sql
GRANT USAGE ON SCHEMA finstar TO fin_read;
GRANT SELECT ON ALL TABLES IN SCHEMA finstar TO fin_read;
ALTER DEFAULT PRIVILEGES FOR ROLE cloud IN SCHEMA finstar GRANT SELECT ON TABLES TO fin_read;
```

Pipeline cũng cần sửa để không lặp lại ở lần chạy 20:00 và sáng mai: sau bước `RENAME` trong `pg_import.py` phải chạy lại các lệnh GRANT trên. Đây là thay đổi pipeline, chưa làm.

**Các chỗ bản 1 nói sai hoặc chưa đủ bằng chứng:**
1. "225 nến/phiên" không đúng cho toàn bộ dữ liệu. Trung bình là 207,1 nến/mã/phiên, trung vị 223, và 225–226 chỉ là mức của những phiên đầy đủ nhất.
2. "Không có nến trong giờ nghỉ trưa" đúng với giờ nghỉ 11:30–13:00 nói chung, nhưng có 103 nến mốc đúng 11:30 và 103 nến mốc đúng 14:30 (xem mục 1.3).
3. "ATO gộp vào nến 09:15" chưa được kiểm chứng. Nến đầu tiên của các phiên nằm trong khoảng 09:15–09:21, không có nến 09:00–09:14.
4. `adj_close_pit` được mô tả là "chuỗi điều chỉnh". Đúng hơn là chuỗi tích luỹ từ `return` (xem mục 3.3), và lệch với nến 1 phút ở một số mã (xem mục 1.4). Bản 1 chưa nêu điều này.
5. Bản 1 không nêu lệch cơ sở giá giữa nến 1 phút và bảng ngày. Đây là phát hiện quan trọng nhất của lần kiểm tra này.

## 1. Tính nhất quán của nến 1 phút

### 1.1 Đối chiếu tổng số

Dữ liệu: `finstar_app.market.intraday_bars`, 1.197.152 dòng, 47 mã, 123 phiên/mã (5.781 cặp mã–ngày), không trùng khoá.

| Đại lượng | Giá trị |
|---|---|
| Số cặp mã–ngày | 5.781 |
| Số nến tối đa mỗi phiên (đầy đủ) | 226 (xem 1.2) |
| Kỳ vọng nếu mọi phiên đều đầy đủ | 5.781 × 226 = 1.306.506 |
| Thực tế | 1.197.152 |
| Thiếu | 109.354 nến (8,37%) |
| Trung bình nến/cặp mã–ngày | 207,1 |
| Trung vị | 223 |
| Cặp có dưới 200 nến | 1.230 (21%) |
| Cặp có dưới 100 nến | 138 (2,4%) |
| Số nến tối thiểu một cặp | 17 |

Độ phủ theo tháng (nến trung bình / 226): tháng 4: 96,3%; tháng 5: 94,1%; tháng 6: 90,1%; tháng 7: 91,2%; tháng 8: 91,0%; tháng 9: 91,1%; tháng 10: 91,6%. Độ phủ không suy giảm theo thời gian.

### 1.2 Vì sao con số kỳ vọng là 226

Phân bố số nến theo phút: mỗi phút từ 09:15 đến 11:29 có khoảng 5.030–5.770 nến (135 phút); mỗi phút từ 13:00 đến 14:29 có khoảng 5.280–5.640 nến (90 phút). Các phút 14:30–14:44 không có nến riêng: giao dịch ATC được gộp vào một nến mốc 14:45 có mặt ở tất cả 5.781 cặp. Tổng: 135 + 90 + 1 = 226.

### 1.3 Các nến mốc 11:30 và 14:30

Có 103 nến mốc 11:30 (khối lượng trung bình 28.804) và 103 nến mốc 14:30 (khối lượng trung bình 59.377), không có nến nào khối lượng 0. Đây là mốc kết thúc phiên sáng và đầu ATC, không phải phút giao dịch thông thường. Số lượng nhỏ và không đều (chỉ 103 trên 5.781 cặp) nên chưa rõ nguồn: có thể do nhà cung cấp gắn mốc khi phiên kết thúc sớm hoặc trùng giờ nghỉ. Cần xác minh trước khi dùng chúng làm nến.

### 1.4 Đối chiếu với bảng ngày (`fin_cap.finstar.ohlcv_daily`)

Đối chiếu từng cặp mã–ngày (5.781 cặp, khớp 1:1, không thiếu cặp nào ở hai phía):

| Trường | Kết quả |
|---|---|
| Khối lượng: tổng nến 1 phút / khối lượng ngày | Trung vị 0,9986; 99,3% cặp lệch dưới 1%; 100% cặp lệch dưới 5% |
| Giá đóng cửa: nến 14:45 / `close` ngày | Khớp chính xác 62,2% (3.595 cặp); 2.186 cặp lệch |

Toàn bộ 2.186 cặp lệch đều nằm trong năm 2026 (115 trên 123 ngày). 94% lệch trên 1%. Các trường hợp lệch có tỷ lệ ổn định theo từng mã trong một giai đoạn: HDB 1,300; GMD 1,500; KDH 1,100; FPT 1,100 (ở một số giai đoạn); VPB 1,283 rồi 1,260, và về 1,000 từ 30/09. Khoảng 60% các cặp lệch có tỷ lệ gần như không đổi trong cùng một mã (max/min < 1,01).

Tỷ lệ `close ngày / close nến 1 phút` khớp với tích các hệ số đổi số cổ phiếu sau đó trong 65% mẫu (861 cặp, sai số dưới 0,01). Phần còn lại chưa giải thích được, có thể do cổ tức bằng tiền mặt hoặc nguyên nhân khác.

**Kết luận.** Nến 1 phút (từ vnstock VCI) và bảng ngày (`ohlcv_daily`) dùng hai cơ sở điều chỉnh khác nhau cho các sự kiện quyền/cổ tức cổ phiếu. Suy luận mạnh nhất: nến 1 phút được điều chỉnh ngược về cơ sở hiện tại, còn `close` ngày là giá giao dịch thực. Chưa đối chiếu với sàn để xác nhận. Hệ quả: một biểu đồ hiển thị đồng thời 1 phút và 1 ngày sẽ có bậc thang tại ranh giới ngày với các mã có sự kiện, ví dụ VPB giảm khoảng 22% giữa hai nguồn trước 30/09. Biểu đồ đơn một khung không bị ảnh hưởng.

### 1.5 Độ tin cậy của khối lượng và giá

- Khối lượng đối chiếu tốt (xem trên).
- Giá đóng cửa lệch do cơ sở điều chỉnh, không phải do sai số ngẫu nhiên.
- Không có cặp trùng hay thiếu phiên giữa hai nguồn.

## 2. Coverage thực tế theo nhóm dữ liệu

| Nhóm | Phạm vi đã đo | Kết luận |
|---|---|---|
| Nến ngày OHLCV | 48 mã, 81.312 dòng, 2020-01-02→19/10. 550 dòng không giao dịch (ITA ngừng từ 09/2024) | Đầy đủ cho 47 mã đang giao dịch. ITA chỉ có lịch sử đến 09/2024 |
| Nến 1 phút | 47 mã, 123 phiên, độ phủ 90–96% theo tháng | Đầy đủ có khoảng trống; không dùng để kết luận "đầy đủ" |
| Khối ngoại | 48 mã, 2020→; năm 2020 có 9,6% cặp mua và bán đều 0; 2025: 0,5%; 2026: 0% | Đầy đủ từ 2021, cần ghi chú cho 2020 |
| Chỉ báo (features_explain) | 48 mã, NULL: rsi14 0,8%, macd_h 2,6%, pctb 2,0% | Đầy đủ, NULL ở các phiên đầu |
| VN-Index | 1.964 điểm, 2018-12-03→19/10; phủ mọi ngày giao dịch của 48 mã | Đầy đủ, chỉ có giá đóng cửa |
| Vĩ mô | 14 chuỗi `macro_series` + `macro_indicators` (us10y dừng 23/09) | Đầy đủ, khác nhau về độ trễ |
| Sự kiện | `macro_events` (xăng, 367), `sbv_policy_rate_events` (17) | Hẹp, chỉ 2 loại |
| Danh mục | `public.stocks`: ngành ICB trống 26/48 mã; VN30 28 mã, VNSI 20 mã (hiện tại) | Thiếu ngành chuẩn |
| BCTC quý (Parquet) | 48 mã, 34–35 kỳ, 2018Q1→2026Q2 (KBC có 2026Q3); ngày công bố 100% | Đầy đủ theo kỳ, không có trong DB |

## 3. Xác minh các chỉ số tài chính

### 3.1 Số cổ phiếu và EPS

- `ohlcv_daily.shares_outstanding` có từ 2020, và có 547 lần đổi giá trị ở 44 mã (ví dụ ACB đổi 1,30 lần ngày 20/08/2020, 1,25 lần ngày 10/06/2021). Đây là các đợt phát hành thêm và cổ phiếu thưởng.
- EPS theo kỳ = LNST công ty mẹ TTM / số cổ phiếu bình quân. Phải dùng số cổ phiếu đã điều chỉnh cho các đợt thưởng để so sánh EPS lịch sử giữa các kỳ. Chưa kiểm chứng: không thấy bảng EPS điều chỉnh trong DB hay parquet, nên chưa biết lịch sử EPS có được điều chỉnh hay không.
- **Kết luận:** EPS hiện tại có thể tính; EPS lịch sử cần điều chỉnh hồi tố, chưa xác minh được. Đưa về NHÓM 3.

### 3.2 P/E và P/B lịch sử

- Công thức đề xuất: P/E = `market_cap` / LNST công ty mẹ TTM; P/B = `market_cap` / `bsa78` (tên mã: "Owner's Equity", "Vốn chủ sở hữu").
- Đã xác nhận `market_cap` = `close` × `shares_outstanding` (FPT 19/10: 107.675.048.700.000 so với 107.675.048.700.800, chênh 800 đồng, tức làm tròn).
- Mức hiện tại (19/10, dùng TTM 4 quý gần nhất, chưa kiểm với nguồn ngoài): FPT P/E 10,8, P/B 2,63; HPG 7,5 và 1,23; VCB 11,3 và 1,89; ACB 7,5 và 1,18; BVH 15,8 và 1,96; SSI 12,4 và 1,46; KBC 14,0 và 0,88. Trung vị P/E toàn 48 mã: 10,8.
- **Điều kiện bắt buộc để tính P/E lịch sử đúng:** LNST TTM tại ngày t chỉ được dùng các quý có `income_statement_public_date` ≤ t (tránh nhìn trước). Dữ liệu ngày công bố có đủ 100%.
- Các ngân hàng và bảo hiểm có cấu trúc báo cáo khác (xem 3.5). Chỉ số P/E, P/B cho nhóm này chưa kiểm chứng.
- **Kết luận:** tính được cho phi ngân hàng, cần quy tắc PIT và kiểm chứng số liệu. Đưa về NHÓM 3.

### 3.3 Giá điều chỉnh và corporate actions

- `adj_close_pit` được tính trong `finstar/ohlcv/pipeline/clean.py`: `exp(cumsum(log1p(return)))`, neo bằng 1 ở phiên đầu. `return` lưu trong DB có hai nguồn (`ret_method`): `close/ref` cho 80.347 dòng và `vendor_adj` cho 415 dòng.
- Với 80.446 trên 80.762 dòng (99,6%), `return` = `close/ref_price − 1`. Giá tham chiếu `ref_price` của sàn đã điều chỉnh cho các sự kiện quyền, nên chuỗi tích luỹ phản ánh được quyền mua. Ví dụ: ACB giảm 23% ngày 20/08/2020 do sự kiện quyền, và `close/ref` cũng chỉ ra khoảng −23%.
- Có 291 ngày (45 mã) có `ref_price` lệch trên 2% so với `close` phiên trước, trong đó 154 ngày trùng với một lần đổi số cổ phiếu.
- **Kết luận:** `adj_close_pit` xử lý được quyền và cổ phiếu thưởng qua giá tham chiếu. Chưa xác minh cổ tức tiền mặt có được điều chỉnh đúng hay không (không có bảng sự kiện cổ tức để đối chiếu). Nến 1 phút dùng cơ sở khác (mục 1.4). Đưa A3 và C5 về NHÓM 3.

### 3.4 Doanh thu, LNST, dòng tiền: theo quý riêng hay lũy kế

- Kiểm định hình dạng: với NPAT (`isa20`), tỷ lệ cặp mã–năm có Q2 ≈ 2×Q1 (dấu hiệu lũy kế) là 4,9% trên 384 cặp; tỷ lệ tăng đơn điệu Q1≤Q2≤Q3≤Q4 là 13,5%. Với CFO (`cfa18`): 3,1% và 7,6%.
- Ví dụ FPT 2024: `isa20` = 2,16T, 2,29T, 2,48T, 2,50T (không tăng gấp đôi, không luỹ kế). `cfa18` = −0,66T, 3,73T, 3,24T, 5,40T (không đơn điệu).
- **Kết luận:** phần lớn dữ liệu là theo quý rời rạc. Kiểm định này là heuristic, không đảm bảo từng mã. Trước khi làm TTM hay YoY, cần xác nhận từng mã trong danh sách bất thường. Quy tắc: TTM = tổng 4 quý liền kề, không cộng luỹ kế.

### 3.5 Công thức theo loại doanh nghiệp

Từ mã chỉ tiêu có khác 0 trong parquet, phát hiện 4 họ mã:

| Loại | Mẫu | Họ mã đang có | Ghi chú |
|---|---|---|---|
| Phi tài chính | FPT | isa 24 mã, bsa, cfa | Doanh thu `isa3` (hoặc `isa1`), LNST `isa20`/`isa22`, CFO `cfa18`, nợ vay `bsa56`+`bsa71` (theo code) |
| Ngân hàng | ACB | isb 17 mã (`isb38` = Tổng thu nhập hoạt động, `isb39` = chi phí QLDN, `isb27` = thu nhập lãi thuần, `isb40`, `isb41` = trích lập dự phòng), isa 7 mã | `isa20`/`isa22` vẫn có ở ngân hàng, 48/48 mã. Doanh thu dùng `isb38`, không phải thu nhập lãi |
| Chứng khoán | SSI, VCI, VND | iss 37–45 mã, isa 15–17 mã | Code pipeline (`05d`) coi chứng khoán dùng `isa*`. Mẫu cho thấy họ `iss*` mới là chủ yếu. **Chưa xác minh** |
| Bảo hiểm | BVH | isi 51 mã, isa 16 mã, không có `isa3` | Pipeline ghi đúng là không có doanh thu `isa3`; doanh thu bảo hiểm nằm ở họ `isi*`, chưa ánh xạ |

Các tên trường đã đối chiếu với từ điển chính thức trong `Data_Folder/Data_BCTC/docs_phases/BCTC_Process/10_Vietcap_Statements/raw/` (HPG và VCB):
- `bsa53` Total Assets; `bsa78` Owner's Equity; `bsa56` Short-term borrowings; `bsa71` Long-term borrowings.
- `isa3` Net sales (doanh thu thuần); `isa20` NPAT; `isa22` NPAT attributable to parent; `isa5` Gross Profit.
- `cfa18` Net cash from operating activities.
- `isb38` Total Operating Income; `isb27` Net Interest Income; `isb40` Pre-provision profit; `isb41` Provision for credit losses.

**Kết luận:** công thức đầy đủ được cho phi tài chính. Ngân hàng dùng `isb*`, cần công thức riêng cho doanh thu và nợ. Chứng khoán và bảo hiểm cần ánh xạ thêm trước khi dùng. Đưa D4 (ngân hàng/bảo hiểm), D5, D6, D7 về NHÓM 3 hoặc ghi rõ phạm vi.

## 4. Matrix 26 biểu đồ với 3 mức sẵn sàng

Ký hiệu: **DA** = DATA AVAILABLE (dữ liệu gốc có thật), **CR** = COMPUTATION READY (đủ dữ liệu để tính đúng chỉ số), **AR** = API READY (backend hiện có endpoint trả dữ liệu phù hợp cho FE). Giá trị: YES, PARTIAL, NO.

| # | Biểu đồ | DA | CR | AR | Nhóm | Ghi chú |
|---|---|---|---|---|---|---|
| A1 | Nến 1m / 5m / 15m / 1D / 1W | YES | YES | YES | 1 | Xem chung 1m và 1D trên cùng biểu đồ: PARTIAL (mục 1.4) → NHÓM 3 cho phần đó |
| A2 | Khối lượng, MA20, RVOL | YES | YES | PARTIAL | 1 | Khối lượng có trong bars; MA20 và RVOL tính FE |
| A3 | Hiệu suất 1W–1Y, YTD, drawdown, 52 tuần | YES | PARTIAL | NO | 3 | Cần `adj_close_pit` đã xác minh cổ tức; chưa có endpoint |
| A4 | Bảng giá 48 mã | YES | YES | PARTIAL | 1 | Có giá, KL, %, thời điểm (47 mã). Thiếu trần/sàn live, GTGD live, dư mua/bán live (NHÓM 4) |
| B1 | MA20, MA50, MA100, MA200, EMA12, EMA26 | YES | YES | YES | 1 | Chỉ MA20/MA50 đang vẽ; MA100/200 và EMA FE tính |
| B2 | RSI | YES | YES | PARTIAL | 2 | `features_explain` chỉ trả giá trị ngày cuối; cần endpoint chuỗi; công thức rsi14 chưa xác minh |
| B3 | MACD 12/26/9 | YES | YES | YES | 1 | FE tính từ close; đối chiếu với `macd_h` đã lưu |
| B4 | Bollinger | YES | YES | YES | 1 | FE tính từ close |
| B5 | ATR14 | YES | YES | YES | 1 | Có high, low, close trong bars |
| B6 | Đột biến KL trong phiên | YES | PARTIAL | NO | 2 | Cần baseline cùng mốc phút qua 123 phiên; chưa tính, chưa endpoint |
| C1 | Độ rộng 48 mã (tăng/giảm/đứng/trần/sàn) | YES | YES | YES | 1 | Overview đã có close, ref, trần, sàn từng mã. Tăng trần/giảm sàn chưa đếm |
| C2 | Thanh khoản 48 mã, MA20 | YES | YES | NO | 2 | Toàn sàn HNX/UPCoM/HOSE: NO → NHÓM 4 |
| C3 | Heatmap ngành | YES | YES | YES | 1 | Treemap đã có (đã triển khai) |
| C4 | Khối ngoại | YES | YES | PARTIAL | 1 (tuần) / 2 (ngày, lũy kế, top) | Biểu đồ tuần đã có; ngày và lũy kế cần endpoint |
| C5 | RS so với VN-Index | YES | PARTIAL | NO | 2 | `rs20` chưa xác minh định nghĩa; cần điều chỉnh (mục 3.3) và endpoint chuỗi VN-Index |
| C6 | Đóng góp điểm VN-Index | NO | NO | NO | 4 | Thiếu lịch sử rổ, free-float, hệ số chia |
| D1 | Doanh thu, LNST theo quý | YES | YES | NO | 2 | Parquet, chưa vào DB; ngân hàng/bảo hiểm cần ánh xạ (3.5) |
| D2 | Tăng trưởng YoY, QoQ | YES | YES | NO | 2 | Đủ 34 kỳ/mã, theo quý rời rạc (3.4) |
| D3 | LNST vs CFO | YES | YES | NO | 2 | CFO theo quý rời rạc, 48/48 mã |
| D4 | Nợ vay, đòn bẩy | YES | YES | NO | 2 (phi NH) / 3 (NH, BH) | Nợ vay `bsa56`+`bsa71` cho phi ngân hàng; ngân hàng chưa xác minh |
| D5 | ROE, ROA, EPS | YES | PARTIAL | NO | 3 | EPS cần số cổ phiếu điều chỉnh hồi tố (3.1) |
| D6 | P/E, P/B lịch sử | YES | PARTIAL | NO | 3 | Cần quy tắc PIT và kiểm chứng (3.2) |
| D7 | So sánh cùng ngành | YES | YES | NO | 2 | Dùng 10 nhóm `Stock_universe.json`, không dùng ICB |
| E1 | VN-Index (line / OHLC) | YES | YES (line) / NO (OHLC) | PARTIAL | 2 (line) / 4 (OHLC) | Overview chỉ có 60 điểm, cần endpoint lịch sử |
| E2 | USD/VND, DXY, Brent, S&P | YES | YES | NO | 2 | Overview chỉ có giá trị mới nhất |
| E3 | Lịch sự kiện vĩ mô | PARTIAL | PARTIAL | YES | 3 | Chỉ 2 loại; danh sách đã hiển thị, chưa chồng lên biểu đồ |

Kết quả nhóm: **NHÓM 1 = 10 dòng**, **NHÓM 2 = 11 dòng**, **NHÓM 3 = 4 dòng**, **NHÓM 4 = 1 dòng** (C6), cộng 26. Một số dòng có hai phần thuộc hai nhóm, ghi chú trong bảng.

**Mức DA/CR/AR tổng hợp (đếm từ bảng trên):** DA: YES 25, PARTIAL 1 (E3), NO 1 (C6). CR: YES 19, PARTIAL 6 (A3, B6, C5, D5, D6, E3), NO 1 (C6). AR: YES 8 (A1, B1, B3, B4, B5, C1, C3, E3), PARTIAL 5 (A2, A4, B2, C4, E1), NO 13.

## 5. Chi tiết theo nhóm

Mỗi dòng ghi: bảng/cột, đầu vào, công thức, khoảng thời gian, số mã, hạn chế.

### NHÓM 1: có đủ dữ liệu và API, triển khai FE được ngay

| Biểu đồ | Bảng/cột | Đầu vào | Công thức | Khoảng thời gian | Số mã | Hạn chế |
|---|---|---|---|---|---|---|
| A1 nến 1D/1W | `fin_cap.finstar.ohlcv_daily`: open, high, low, close, volume | bars từ `/market/ohlcv` | 1W gộp theo tuần | 2020→19/10 | 48 (ITA dừng 09/2024) | Giá chưa điều chỉnh |
| A1 nến 1m/5m/15m | `finstar_app.market.intraday_bars` | bars từ `/market/ohlcv` | gộp theo khung phút | 23/04/2026→nay | 47 | Độ phủ 90–96%; 14:45 là nến ATC gộp |
| A2 khối lượng, MA20, RVOL | `ohlcv_daily.volume` | volume từ bars | MA20 = TB 20 phiên; RVOL = vol / MA20 | 2020→nay | 48 | Cần 20 phiên hợp lệ |
| A4 bảng giá phiên hiện tại | `intraday_bars` qua `last_quotes` | `/market/quotes` | % = giá / ref − 1 | phiên hiện tại | 47 | Thiếu trần, sàn, GTGD live |
| B1 MA20/50/100/200, EMA12/26 | `ohlcv_daily.close` | bars 1D (≤2000) | TB động | 2020→nay | 48 | MA200 cần warm-up 200 phiên |
| B3 MACD 12/26/9 | `ohlcv_daily.close` | bars 1D | EMA12 − EMA26; signal = EMA9 | 2020→nay | 48 | Đối chiếu với `features_explain.macd_h` cho 1 mã |
| B4 Bollinger | `ohlcv_daily.close` | bars 1D | SMA20 ± 2σ | 2020→nay | 48 | — |
| B5 ATR14 | `ohlcv_daily.high, low, close` | bars 1D | TR trung bình 14 phiên | 2020→nay | 48 | Phiên không giao dịch bỏ qua |
| C1 độ rộng 48 mã | `ohlcv_daily.close, ref_price, ceiling_price, floor_price` | `/market/overview` | đếm tăng, giảm, đứng, tăng trần (`close ≥ trần`), giảm sàn (`close ≤ sàn`) | phiên hiện tại | 48 | Chỉ 48 mã, không phải toàn sàn |
| C3 heatmap ngành | `market_cap, close, ref_price, matched_value`; `Stock_universe.json` | `/market/overview` | treemap | phiên hiện tại | 48 | Đã triển khai |
| C4 khối ngoại theo tuần | `ohlcv_daily.foreign_buy_val, foreign_sell_val` | `/market/foreign-flow` | ròng tuần = Σ mua − Σ bán | 16 tuần gần nhất | 48 | Đã triển khai; 2020 có nhiều phiên bằng 0 |

Hệ quả cho NHÓM 1: các biểu đồ 1D, 1W, 1m, 5m, 15m có thể làm riêng từng khung. Không đưa 1m và 1D vào cùng biểu đồ cho đến khi thống nhất cơ sở giá (mục 1.4).

### NHÓM 2: đủ dữ liệu, cần tính toán hoặc bổ sung backend/ETL

| Biểu đồ | Bảng/cột | Đầu vào | Công thức | Khoảng thời gian | Số mã | Hạn chế |
|---|---|---|---|---|---|---|
| B2 RSI14 (chuỗi) | `fin_cap.finstar.features_explain.rsi14` | cần endpoint chuỗi | công thức rsi14 chưa xác minh | 2020→nay | 48 | NULL 0,8%; `/market/stocks` chỉ trả ngày cuối |
| B6 đột biến KL trong phiên | `finstar_app.market.intraday_bars.volume` | cần endpoint + baseline | KL phút hiện tại / TB cùng phút 20 phiên | 123 phiên | 47 | Chưa tính, cần thiết kế baseline |
| C2 thanh khoản 48 mã | `ohlcv_daily.matched_value` | cần endpoint tổng | tổng GTGD, MA20 của tổng | 2020→nay | 48 | Không có HNX, UPCoM, toàn HOSE |
| C4 ngày, lũy kế, top | `ohlcv_daily.foreign_*` | cần endpoint ngày | ròng ngày, lũy kế 5/20, top 10 | 2020→nay | 48 | 2020 có nhiều phiên bằng 0 |
| C5 RS vs VN-Index | `ohlcv_daily.close` (hoặc `adj_close_pit` sau xác minh), `macro_series.vnindex` | cần endpoint VN-Index chuỗi | RS = (1+r_mã)/(1+r_VNI), cửa sổ 1/3/6 tháng | 2018→nay (VN-Index) | 48 | Phụ thuộc mục 3.3; `rs20` chưa rõ |
| D1 doanh thu, LNST theo quý | parquet: `isa3`, `isa20`, `isa22`, ngày công bố | cần ETL vào DB và endpoint | YoY = (kỳ − cùng kỳ) / cùng kỳ | 2018→2026 | 48 (BVH không có `isa3`) | Ngân hàng dùng `isb38`; bảo hiểm cần `isi*` |
| D2 tăng trưởng YoY, QoQ | như D1 | như D1 | như D1 | như D1 | 48 | Theo quý rời rạc (3.4) |
| D3 LNST vs CFO | parquet: `isa20`, `cfa18` | như D1 | trực tiếp theo quý | như D1 | 48 | CFO theo quý rời rạc |
| D4 nợ vay, đòn bẩy (phi NH) | parquet: `bsa56`, `bsa71`, `bsa53`, `bsa78` | như D1 | (vay ngắn + dài) / vốn chủ; nợ phải trả / tổng tài sản | như D1 | 36 phi NH | Ngân hàng, bảo hiểm → NHÓM 3 |
| D7 so sánh cùng ngành | `Stock_universe.json` (10 nhóm), parquet, `ohlcv_daily.market_cap` | như D1 | bảng nhóm: vốn hoá, P/E, ROE, ... | kỳ mới nhất | 48 | Dùng 10 nhóm; ICB thiếu 26/48 |
| E1 VN-Index (line) | `macro_series.vnindex.value` | cần endpoint lịch sử | line theo ngày | 2018-12-03→nay | chỉ số | Overview chỉ có 60 điểm |
| E2 USD/VND, DXY, Brent, S&P | `macro_series.value`; `macro_indicators.us10y` | cần endpoint chuỗi | line theo ngày | theo chuỗi | vĩ mô | S&P dừng 16/10; us10y dừng 23/09 |

### NHÓM 3: chưa đầy đủ hoặc cần xác minh trước khi dùng

| Biểu đồ | Bảng/cột | Điều kiện cần xác minh | Phạm vi tạm thời được phép |
|---|---|---|---|
| A3 hiệu suất, drawdown, 52 tuần | `ohlcv_daily.adj_close_pit` | cổ tức tiền mặt có được điều chỉnh hay chưa; so với lịch sự kiện | Hiệu suất từ giá thô, ghi rõ không điều chỉnh cổ tức |
| A1 nến 1m + 1D chung một biểu đồ | `intraday_bars` và `ohlcv_daily` | thống nhất cơ sở điều chỉnh (mục 1.4) | Không gộp chung cho đến khi thống nhất |
| C5 RS vs VN-Index (phần `rs20`) | `features_daily.rs20` | định nghĩa rs20 | Tự tính RS, không dùng rs20 |
| D4 nợ vay ngân hàng, bảo hiểm | `bsa56`, `bsa71` cho NH và BH | kiểm tra các trường nợ cho NH và BH | Chỉ phi ngân hàng |
| D5 EPS (lịch sử) | `shares_outstanding`, `isa22` | điều chỉnh số cổ phiếu hồi tố | EPS hiện tại, ghi rõ không điều chỉnh lịch sử |
| D6 P/E, P/B lịch sử | `market_cap`, `isa22` TTM, `bsa78`, ngày công bố | quy tắc PIT, kiểm chứng số liệu, ngân hàng/bảo hiểm | P/E, P/B phi NH, PIT bắt buộc |
| E3 lịch sự kiện | `macro_events`, `sbv_policy_rate_events` | các loại sự kiện khác | Chỉ xăng và lãi suất SBV |

### NHÓM 4: thiếu dữ liệu bắt buộc, chưa triển khai được

| Biểu đồ | Thiếu gì | Có bổ sung được từ DB hiện tại không |
|---|---|---|
| C6 đóng góp VN-Index | lịch sử rổ, free-float, hệ số chia, quy tắc chỉ số | Không |
| C2 (toàn sàn) | dữ liệu HNX, UPCoM, toàn HOSE | Không |
| E1 VN-Index OHLC | open, high, low, volume của chỉ số | Không |
| A4 phần live | trần, sàn, GTGD trong phiên, dư mua/bán trong phiên | Không. Worker chỉ lưu OHLC và KL mỗi phút |

## 6. Dữ liệu có nhưng web chưa dùng

- `features_daily`: obi5, szr5, ma20gap, ma20_50, dist_hi252, dist_lo252, bbw, volratio, beta60, rs20, fnet5, fown, fown_chg20, m_orderbook, m_foreign, m_hilo, m_mom. Không endpoint nào đọc bảng này.
- `macro_daily`: fx_ret5/20, usd_ret, brent_ret, spx_ret1/5, vni_ret5/20, vni_vol20, vni_dd252. Không đọc.
- `public.macro_indicators.us10y`, `dxy`, `brent_oil`, `usdvnd`. Không đọc.
- `finstar_gt.sbv_policy_rate_events` (17). Không đọc.
- `ohlcv_daily.buy_order_count`, `buy_order_vol`, `sell_order_*`: web chỉ hiện KL đặt mua/bán ở chi tiết mã.
- `ohlcv_daily.adj_close_pit`: không endpoint nào trả.
- `public.stocks.is_vn30`, `is_vnsi`: không hiển thị.
- Parquet BCTC theo quý (48 mã, 2018→2026): không vào DB, không endpoint.

## 7. Thứ tự xây biểu đồ khuyến nghị

**Đã triển khai trên web, không xây lại:**
- Nến 1D, 1W, 1m, 5m, 15m có khối lượng, MA20, MA50 và đường trần/tham chiếu/sàn (`CandleChart.tsx`).
- Treemap ngành (`Treemap.tsx`), dải giá chạy và KPI độ rộng (`TickerTape.tsx`, `Kpi.tsx`).
- Dòng tiền khối ngoại theo tuần và sự kiện vĩ mô (`FlowAndEvents.tsx`).
- Bảng 48 mã có sắp xếp, và các tab chi tiết mã (tổng quan, kỹ thuật (số), tài chính năm, tin, ESG).
- Trang Dự báo (`PredictionsPage.tsx`).

**Chưa có, đủ dữ liệu, xây được ngay bằng FE (không đổi backend):**
1. **Bollinger và MA100/MA200 chồng lên nến** (B1, B4): mở rộng `CandleChart`, tính từ bars 1D đã có.
2. **MACD với histogram ở dưới** (B3): tính từ close; đối chiếu với `macd_h` của một mã trước khi công bố.
3. **ATR14** (B5): tính từ high, low, close.
4. **Khối lượng MA20 và RVOL** (A2): tính từ volume đã có trong bars.
5. **Đếm tăng trần và giảm sàn trong độ rộng** (C1): đã có ceiling và floor trong overview.

**Chưa có, cần backend nhỏ trước:**
6. **RSI14 theo chuỗi** (B2): một endpoint trả `features_explain` theo khoảng ngày. Trước đó cần xác minh công thức rsi14.
7. **Khối ngoại theo ngày và lũy kế 5/20 phiên** (C4 mở rộng): một endpoint chuỗi ngày.

**Cần ETL trước:**
8. **Doanh thu, LNST theo quý và tăng trưởng YoY** (D1, D2): đưa parquet vào DB và thêm endpoint. Chỉ làm sau khi thống nhất ánh xạ ngân hàng và bảo hiểm.

Không đề xuất: P/E, P/B lịch sử (NHÓM 3), hiệu suất và drawdown (NHÓM 3), C6 và toàn sàn (NHÓM 4).

## 8. Việc cần phê duyệt trước khi làm tiếp

1. **Khôi phục quyền `fin_read` trên schema `finstar`** (GRANT ở mục 0). Đây là thay đổi DB, và web đang lỗi cho đến khi có.
2. **Sửa pipeline `pg_import.py`** để GRANT lại sau khi đổi tên schema. Đây là thay đổi pipeline.
3. **Chọn cơ sở giá thống nhất** giữa nến 1 phút và bảng ngày (mục 1.4): (a) giữ giá thô và thêm cột điều chỉnh riêng, hoặc (b) điều chỉnh nến 1 phút theo hệ số đổi số cổ phiếu. Tôi không tự chọn vì ảnh hưởng đến mọi biểu đồ.
4. Quyết định về ngân hàng và bảo hiểm (NHÓM 3) nếu muốn đưa P/E, P/B và nợ vay vào trước.

## 9. Phương pháp và giới hạn

- Truy vấn read-only: `fin_read` (fin_cap) và `finstar_app` trong transaction read-only, `statement_timeout` 60 giây. Không dùng role superuser để đọc số liệu.
- Đối chiếu nến 1 phút với bảng ngày dùng `Data_Folder/Data_OHLC/ohlcv_daily.csv` (xuất 20/10 18:20). Chưa đối chiếu CSV trực tiếp với DB vì quyền `finstar` đang lỗi; cần kiểm lại sau khi GRANT.
- Không gọi API bên ngoài, không tạo dữ liệu giả, không đổi database, pipeline hay API, không train model.
- Công thức P/E, P/B và kết quả kiểm định hình dạng là kiểm tra nội bộ. Chưa đối chiếu với nguồn ngoài.
- Chưa xác minh: lịch cổ tức tiền mặt, cổ phiếu quỹ, công thức rsi14, rs20, lệnh ATO, nguồn gốc mốc 11:30 và 14:30, các mã trong họ `iss*` và `isi*`.
