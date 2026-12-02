# Đồ thị quan hệ (DB explorer → "Đồ thị quan hệ")

Dữ liệu: đồ thị đóng băng 02/12/2026 (`frozen_merged_2026-12-02/edge_events.parquet`, sha256 `fb52ff51…`) = đồ thị KG của Nam
(tin + BCTN) gộp với cạnh BCTC. `export_kg.py` biến nó thành hai file JSON. Backend (`app/modules/data/kg.py`) phục vụ hai file
này, không cần pandas: `GET /api/v1/data/kg/graph` và `GET /api/v1/data/kg/edges/{id}/evidence`. Quyền: `ops:read`.

Nơi đặt file: `UI_UX/BE/data/kg/kg_graph.json` và `kg_evidence.json` (thư mục `data/` không vào git). Muốn để chỗ khác thì đặt `KG_DIR`.
Backend tự đọc lại khi file đổi (so mtime). Không cần khởi động lại.

## Cập nhật hằng tuần (làm tay)

1. Thêm dòng mới vào **cuối** `merged/kg_live_events.parquet` trên PC1. Không sửa và không xoá dòng cũ.
   - Cột giống hệt `edge_events.parquet`.
   - `valid_from` phải **sau** ngày đóng băng. `id` không được trùng id đã có.
   - Muốn tắt một cạnh: thêm một dòng `status = "ended"`.
2. Chạy export trên PC1 (env `finstar`):

   ```
   M="D:/Learning/FPT/Semester 9/AI Capstone/Final_Capstone/04_report/Research_Entity_Graph/merged"
   python -I -X utf8 export_kg.py --frozen "$M/KG_copy/data/frozen_merged_2026-12-02/edge_events.parquet" \
     --live "$M/kg_live_events.parquet" \
     --news "D:/Learning/FPT/Semester 9/AI Capstone/news_daily_pc1/News/v2/data_v2_4/full_canonical_news_v2_4.parquet" \
     --universe "D:/Learning/FPT/Semester 9/AI Capstone/Stock_universe.json" --out kg_out
   ```

   Script tự kiểm. Nếu một kiểm tra sai, nó dừng và không ghi file:
   - khoảng ngày khớp `active()` của Nam ở mọi ngày có thể đổi;
   - số cặp 30/06 khớp báo cáo;
   - không lộ nguyên văn trích dẫn tin hay BCTN.

   Mất khoảng 1 phút.
3. Chép lên minipc:

   ```
   scp kg_out/kg_graph.json kg_out/kg_evidence.json minipc:FPT_Capstone/UI_UX/BE/data/kg/
   ```

Cạnh có dòng live được gắn nhãn "Mới, chưa kiểm". Cạnh chỉ có nguồn BCTC được gắn nhãn "Chưa kiểm". Lý do: 214 chỗ một công ty vừa
được ghi là công ty con vừa là công ty liên kết, chưa ai soát. Trên web, ngày "cập nhật tới" lấy theo dòng live mới nhất.

Khi đổi bản đóng băng, chạy thêm `--nam <frozen của Nam> --fixture ../../FE/src/modules/data/kg/kg_parity.fixture.json`,
rồi chạy `pnpm vitest run src/modules/data/kg`.

Tab 3D (mặc định) đọc thêm trường `nd` của mỗi cạnh: danh sách [ngày, cơ chế] của các dòng tin tức / BCTN / live, mỗi dòng
là một "ngôi sao bằng chứng". File `kg_graph.json` xuất trước ngày 02/12/2026 (bản 2D) không có `nd`, nên khi deploy bản 3D
phải chép file JSON mới.
