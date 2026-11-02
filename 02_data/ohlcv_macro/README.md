# Báo cáo lịch sử thực nghiệm: phần OHLCV và Macro của FinSTAR

Thư mục này tổng hợp toàn bộ các phase đã làm cho khối dữ liệu "Giá và vĩ mô", theo form của báo cáo lịch sử thực nghiệm pipeline BCTC.

| File | Nội dung |
|---|---|
| `00_BAO_CAO_TONG_HOP_OHLCV_MACRO.md` | Báo cáo tổng hợp: tổng quan, nhật ký thời gian, so sánh nguồn, độ phủ, quy tắc thời điểm, kết quả đo bốn fold, bảng 18 vấn đề và cách xử lý, kiểm thử, tồn đọng, bàn giao |
| `phases/01_Phase1_...` | OHLCV: thu thập hai nguồn và hợp nhất |
| `phases/02_Phase2_...` | OHLCV: làm sạch, 21 đặc trưng, nhãn, cửa sổ, chia tập, nghiệm thu |
| `phases/03_Phase3_...` | OHLCV giai đoạn 2: định giá, event study, thẻ bằng chứng |
| `phases/04_Phase4_...` | Macro vòng 1: nguồn và quy tắc thời điểm |
| `phases/05_Phase5_...` | Macro vòng 2: SBV, MOIT, Brent, mô-đun ngành |
| `phases/06_Phase6_...` | Macro vòng 3: Vietcombank, ghép OHLCV, mô hình (b)/(c), `--market vnindex` |
| `phases/07_Phase7_...` | Macro vòng 4: chốt và bàn giao macro-1.0.0 |
| `phases/08_Phase8_...` | Chẩn đoán khối lượng, snapshot, `db_export`, bộ slide |
| `phases/09_Phase9_...` | Review độc lập dữ liệu đầu ra (11/10/2026) |

**Lưu ý:** thư mục chỉ chứa báo cáo (`.md`), không sao chép mã nguồn hay dữ liệu. Vị trí gốc: `ohlcv/`, `macro/`, `db_export/`, `slides/` trong `finstar/`. Các mốc thời gian là thời điểm sửa file lần cuối và nhật ký trong dự án (giờ UTC+7).
