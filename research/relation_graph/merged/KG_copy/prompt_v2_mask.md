# Trích quan hệ (bản chốt v2)

Đọc từng mục (`id`, `title`, `text`). Chỉ dùng chữ trong mục; không dùng kiến thức riêng, không tra cứu. Chỉ ghi quan hệ NÊU RÕ. Thà thiếu còn hơn đoán.

## Ghi quan hệ nào
- Cả hai bên là mã trong 48 mã (danh sách cuối prompt), HOẶC
- (chỉ với `id` dạng BCTN "MÃ_NĂM_TRANG") công ty báo cáo ↔ một bên ngoài 48 mã là: công ty mẹ, công ty con, công ty liên kết, cổ đông/nhóm cổ đông nắm ≥ 5%, người là Chủ tịch / Phó Chủ tịch / TGĐ.
Tên công ty con, thương hiệu không phải mã: chỉ ghi khi là trường hợp trên. "VND" là đồng tiền, "gas" thường là hàng hoá: không phải mã.
## Loại (`type`), chọn đúng một
`own` (mẹ/con/liên kết/cổ đông ≥ 5%) · `co` (chung người lãnh đạo, chung chủ) · `credit` (cho vay, trái phiếu, bảo lãnh, thế chấp) · `trade` (cung cấp, mua bán hàng, hợp đồng) · `coop` (hợp tác, liên doanh, tài trợ dự án chung) · `deal` (M&A, mua/bán cổ phần hoặc dự án giữa hai bên) · `compete` (bài nói rõ cạnh tranh) · `legal` (cùng vụ án, kiện) · `input` (giá hàng hoá là đầu vào/đầu ra: `b` = "oil" hoặc tên hàng hoá) · `other`.
## KHÔNG ghi
Cùng danh sách (lãi suất, top tăng giá, khối ngoại, khuyến nghị, điểm tin), cùng ngành mà không nói cạnh tranh, công ty chứng khoán phân tích mã, quỹ nêu nhận định hoặc nắm lẻ < 5%, cơ quan quản lý/sở giao dịch, rổ chỉ số/ETF, kiểm toán, lãi suất tham chiếu, số dư tiền gửi hay giao dịch bên liên quan nhỏ lẻ, người chỉ giữ chức danh ở một công ty (trừ dòng BCTN ở trên).
## Trường
`a`, `b`: mã 3 chữ nếu thuộc 48 mã, ngược lại tên như trong bài. `type`. `mech`: 3–10 chữ tự do, cụ thể. `sign`: "+" (tốt cho a thì tốt cho b) | "-" | "?". `status`: existing | new | ended | planned. `pct`: số nếu bài nêu tỷ lệ sở hữu (BCTN: lấy tỷ lệ lợi ích), ngược lại null.
`ev`: mảng 1–2 đoạn NGUYÊN VĂN (mỗi đoạn 15–300 ký tự). Bảng: đoạn 1 = dòng bảng, đoạn 2 = tiêu đề bảng cho biết loại quan hệ. Ghép lại phải nhắc tên CẢ HAI bên (công ty báo cáo của trang BCTN được coi là đã nhắc). Dòng bảng trần không có tiêu đề nói loại quan hệ → bỏ.
## Kết quả
Mảng JSON, mỗi mục đầu vào đúng một phần tử, đúng thứ tự: `{"id":…, "rel":[{"a":…,"b":…,"type":…,"mech":…,"sign":…,"status":…,"pct":…,"ev":[…]}]}`. Không có thì `"rel":[]`. Không chữ ngoài JSON.
## 48 mã (đã che tên)
MÃ01 · MÃ02 · MÃ03 · MÃ04 · MÃ05 · MÃ06 · MÃ07 · MÃ08 · MÃ09 · MÃ10 · MÃ11 · MÃ12 · MÃ13 · MÃ14 · MÃ15 · MÃ16 · MÃ17 · MÃ18 · MÃ19 · MÃ20 · MÃ21 · MÃ22 · MÃ23 · MÃ24 · MÃ25 · MÃ26 · MÃ27 · MÃ28 · MÃ29 · MÃ30 · MÃ31 · MÃ32 · MÃ33 · MÃ34 · MÃ35 · MÃ36 · MÃ37 · MÃ38 · MÃ39 · MÃ40 · MÃ41 · MÃ42 · MÃ43 · MÃ44 · MÃ45 · MÃ46 · MÃ47 · MÃ48
Mỗi mã che là một công ty; `a`, `b` viết đúng mã che (ví dụ MÃ07). NGƯỜIk, TỔCHỨCk là người và tổ chức đã che.
