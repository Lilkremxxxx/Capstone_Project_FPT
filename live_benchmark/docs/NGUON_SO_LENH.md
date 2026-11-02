# Nguồn dữ liệu sổ lệnh (order book) lịch sử cho HOSE: khảo sát 22/10/2026

Agent con tìm trên web, chỉ đọc, không đăng ký hay cài đặt gì. Mọi trang được xem ngày 22/10/2026. VERIFIED = đọc trên trang của chính nhà cung cấp; UNVERIFIED = từ diễn đàn hoặc quảng cáo.

**Kết luận:**
- Không thấy nguồn miễn phí hay rẻ nào có **ảnh chụp sổ lệnh lịch sử** (3 bước giá, dư mua/dư bán) hay **dư lệnh ATC** của HOSE giai đoạn 2020–2026.
- Các nhà cung cấp có trả phí (FiinQuant, vnstock bản trả phí, oanor, iTick) chỉ bán sổ lệnh **theo thời gian thực**.
- Chỉ sở giao dịch (sản phẩm "order book statistics" của HOSE, chưa rõ nội dung) và các nguồn doanh nghiệp (ICE, có thể LSEG) có thể giữ lịch sử, với giá không công bố.

**Phương án thực tế:**
1. **Tự ghi từ bây giờ** qua SSI FastConnect Data streaming (VERIFIED, guide.ssi.com.vn):
   - kênh X / X-QUOTE: sổ lệnh 3 mức (HOSE);
   - X-TRADE: lệnh khớp có cột Side (BU/SD);
   - `EstMatchedPrice` trong ATO/ATC.

   Chụp lúc 14:29:59 và sau 14:45 (dư mua trần / dư bán sàn). Cần tài khoản SSI và đăng ký FC Data. Chưa đọc phí và điều khoản phân phối lại.
2. **FiinQuant** (trả phí, có chương trình giáo dục): sổ lệnh chỉ trực tiếp; có lịch sử nến 1 phút kèm khối lượng mua/bán chủ động (bu/sd) và khối ngoại. Năm bắt đầu và giá chưa rõ (info@fiinquant.vn).
3. **CafeF "Thống kê đặt lệnh"** (miễn phí): số lệnh và khối lượng đặt mua/bán theo ngày. Đây là cùng loại với dữ liệu nhóm đã có; không có độ sâu sổ lệnh, không có dư mua/dư bán.
4. **Xin HOSE/HNX bằng công văn của trường:** HOSE có sản phẩm "order book statistics" qua email/FTP (trang năm 2019); HNX bán gói top-3/top-10 trực tuyến. Giá chưa công bố.
5. **LSEG/Refinitiv** nếu trường có thuê bao: một bài PLOS ONE 2023 dùng dữ liệu trade & quote toàn sàn HSX năm 2016. Độ sâu sổ lệnh chưa kiểm chứng.
6. **ICE** (L1/L2 HOSE, lịch sử từ 2012 dạng "Daily") và **Bloomberg** (khoảng 10–180 ngày): giá doanh nghiệp.

Không có trên Kaggle, Hugging Face hay GitHub. Bài VN30F trên GitHub tự ghi vài phiên và nói rõ "không có dataset tick công khai".

URL chính: guide.ssi.com.vn/ssi-products/fastconnect-data; docs.fiinquant.vn/fiinquant-en/available-data-list; en.vietstock.vn/2019/07/about-hoses-market-information-service-113-365572.htm; hnx.vn/vi-vn/dich-vu-cctt/huong-dan-yeu-cau-ky-thuat-sgtc.html; developer.ice.com/fixed-income-data-services/catalog/ho-chi-minh-stock-exchange-hose; journals.plos.org/plosone/article?id=10.1371/journal.pone.0285821; cafef.vn/du-lieu/lich-su-giao-dich-vnm-2.chn; oanor.com/api/hose-api/llms.txt.
