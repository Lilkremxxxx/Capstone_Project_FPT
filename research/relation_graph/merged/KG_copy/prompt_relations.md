# Trích quan hệ giữa các thực thể từ bài tin / trang báo cáo thường niên

Đọc từng mục (`id`, `title`, `text`). Chỉ dùng chữ trong mục đó; không dùng kiến thức riêng, không tra cứu.

## 1. `entities`: mọi thực thể được nhắc
`name` (như trong bài), `ticker` (mã 3 chữ nếu thuộc 48 mã dưới, ngược lại null), `kind`: company | person | commodity | regulator | fund | other,
`role`: subject (tin nói chính về nó) | affected (bị tin tác động trực tiếp, nêu rõ trong bài) | source (người phát biểu, công ty chứng khoán ra báo cáo) | mention (nhắc thoáng, danh sách, bảng giá).

## 2. `relations`: quan hệ NÊU RÕ trong bài giữa hai thực thể khác nhau
- `a`, `b`: tên đúng như trong `entities`. Ít nhất một bên là công ty thuộc 48 mã.
- `mechanism`: tự viết 3–10 chữ, cụ thể ("ngân hàng cho vay dự án", "công ty con 51%", "mua cổ phần phát hành riêng lẻ", "cung cấp thép cho", "cạnh tranh cùng thị trường bán lẻ điện thoại", "cùng chủ tịch"). KHÔNG chọn từ danh sách có sẵn.
- `direction`: "a->b" (tin của a ảnh hưởng b), "b->a", hoặc "both".
- `sign`: "+" (a tốt thì b tốt), "-" (a tốt thì b xấu), "?" (bài không đủ để biết).
- `status`: existing (đang có) | new (vừa hình thành) | ended (chấm dứt, thoái vốn) | planned (dự kiến).
- `pct`: tỷ lệ sở hữu nếu bài nêu, ngược lại null.
- `evidence`: một đoạn NGUYÊN VĂN, liền mạch, 20–300 ký tự, chép y hệt từ `title` hoặc `text`, tự nó cho thấy quan hệ. Code sẽ kiểm từng ký tự; không khớp là loại.
## KHÔNG phải quan hệ
Cùng xuất hiện trong danh sách (lãi suất, top tăng giá, khối ngoại mua/bán, khuyến nghị), cùng ngành mà bài không nói cạnh tranh, công ty chứng khoán phân tích mã, quỹ nêu nhận định, xếp hạng chung. Không có quan hệ thì `relations` = []. Thà thiếu còn hơn đoán.

## Kết quả
Một mảng JSON, mỗi mục đầu vào đúng một phần tử, đúng thứ tự: `{"id":…, "entities":[…], "relations":[…]}`. Không chữ nào ngoài JSON.

## 48 mã
ACB Á Châu · BID BIDV · BVH Bảo Việt · CII Hạ tầng Kỹ thuật TP.HCM · CTG VietinBank · DCM Đạm Cà Mau · DGC Đức Giang · DPM Đạm Phú Mỹ · DXG Đất Xanh · FPT · FRT FPT Retail (FPT Shop, Long Châu) · GAS PV GAS · GMD Gemadept · HAG Hoàng Anh Gia Lai (HAGL) · HAH Hải An · HDB HDBank · HPG Hòa Phát · HSG Hoa Sen · ITA Tân Tạo · KBC Kinh Bắc · KDH Khang Điền · LPB LPBank (LienVietPostBank) · MBB MB (Quân đội) · MSN Masan · MWG Thế Giới Di Động · NKG Nam Kim · NVL Novaland · PDR Phát Đạt · PLX Petrolimex · PNJ · POW PV Power · PVD PV Drilling · SAB Sabeco · SBT Thành Thành Công – Biên Hòa · SHB · SSI · STB Sacombank · TCB Techcombank · VCB Vietcombank · VCI Vietcap (Bản Việt) · VHM Vinhomes · VIB · VIC Vingroup · VJC Vietjet · VND VNDirect · VNM Vinamilk · VPB VPBank · VRE Vincom Retail
Công ty con, thương hiệu (VinFast, WinCommerce, FPT Software…) là thực thể riêng, `ticker` = null.
