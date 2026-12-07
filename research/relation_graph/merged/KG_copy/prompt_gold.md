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
## Thêm cho bộ chấm
Mỗi mục thêm `"ent"`: {mã: vai trò} cho MỌI mã trong 48 mã được nhắc trong mục, vai trò là subject (tin nói chính về nó) | affected (bị tác động trực tiếp, nêu rõ) | source (người phát biểu, CTCK ra báo cáo) | mention (nhắc thoáng, danh sách). Dạng: `{"id":…,"ent":{"VIC":"subject"},"rel":[…]}`.

## 48 mã
ACB Á Châu · BID BIDV · BVH Bảo Việt · CII Hạ tầng Kỹ thuật TP.HCM · CTG VietinBank · DCM Đạm Cà Mau · DGC Đức Giang · DPM Đạm Phú Mỹ · DXG Đất Xanh · FPT · FRT FPT Retail (FPT Shop, Long Châu) · GAS PV GAS · GMD Gemadept · HAG Hoàng Anh Gia Lai (HAGL) · HAH Hải An · HDB HDBank · HPG Hòa Phát · HSG Hoa Sen · ITA Tân Tạo · KBC Kinh Bắc · KDH Khang Điền · LPB LPBank (LienVietPostBank) · MBB MB (Quân đội) · MSN Masan · MWG Thế Giới Di Động · NKG Nam Kim · NVL Novaland · PDR Phát Đạt · PLX Petrolimex · PNJ · POW PV Power · PVD PV Drilling · SAB Sabeco · SBT Thành Thành Công – Biên Hòa · SHB · SSI · STB Sacombank · TCB Techcombank · VCB Vietcombank · VCI Vietcap (Bản Việt) · VHM Vinhomes · VIB · VIC Vingroup · VJC Vietjet · VND VNDirect · VNM Vinamilk · VPB VPBank · VRE Vincom Retail
Công ty con, thương hiệu (VinFast, WinCommerce, FPT Software…) là thực thể riêng, `ticker` = null.
