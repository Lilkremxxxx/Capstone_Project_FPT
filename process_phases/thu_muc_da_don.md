# Thư mục đã dọn và đóng góp của chúng

Ghi lại các thư mục, hướng thử đã bỏ khỏi `D:\Learning\FPT\Semester 9\AI Capstone`, để biết chúng đã đóng góp gì cho bản cuối. Bản nén các thư mục dưới đây, trừ `.playwright-mcp` (md5 `55d58b0e…`, 02/11/2026): minipc `~/FPT_Capstone/pc1_upload_20261102/pc1_folders_20261102.tar`.

| Thư mục | Là gì | Đóng góp cho bản cuối | Phần còn giữ trong repo | Trạng thái |
|---|---|---|---|---|
| `Capstone_Project_FPT/` | Bản clone cũ nhánh `Bang`, chậm 8 commit | Crawler giá và pipeline BCTC bản đầu | Nhánh `Bang`, `02_data/bctc/` | Đã xoá 02/11 |
| `BCTC_minipc/` | Bản rút gọn để crawl phân tán | Cách chia crawl nhiều máy; code trùng `BCTC_Crawler` | `02_data/bctc/BCTC_Process/` | Đã xoá 02/11 |
| `Herdr_Orches/` | Điều phối nhiều agent bằng Herdr | Thử chạy pipeline bằng nhiều agent; không nằm trong chuỗi chạy thật | `process_phases/da_don/Herdr_Orches/`, không gồm `bin/` | Đã xoá 02/11 |
| `data/` | Đặc trưng ESG bổ sung, 08/10 | Thử ESG dạng số; bản cuối ESG chỉ dùng chữ | `02_data/bctn_esg/addon/` | Đã xoá 02/11 |
| `research/` | Khảo sát dữ liệu nào giúp tăng metric head 1, 26/10 | Tài liệu tham khảo cho hướng dữ liệu 26/10 | `process_phases/research/` | Đã xoá 02/11 |
| `.playwright-mcp/` | Log của công cụ duyệt web | Không có | Không giữ, không sao lưu | Đã xoá 02/11 |
| Nội dung cũ của `Final_Capstone/Capstone_Project_FPT/` | Bản 3 commit kèm tài liệu chưa commit | Tài liệu, báo cáo, slide đã vào `main` | `Final_Capstone/` giờ là clone của `main`; dữ liệu lớn chỉ còn trong bản nén | Đã thay 02/11 |

## Hướng thử đã vào repo, thư mục gốc còn giữ

`New_method_training/Seperate_task/` còn chứa chuỗi chạy thật nên chưa xoá. Code của các hướng thử nằm ở `03_model/experiments/`.

| Hướng thử | Kết quả |
|---|---|
| `Training_model/exp_text_v2/` | Thử thêm chữ không phải tin tức vào LightGBM (`process_phases/training/13_them_chu_vao_lightgbm.md`) |
| `laptop_head1/`, `laptop_head1_xs/` | Dò kiến trúc head 1, đi tới MHQc |
| `ablation/` | Bỏ từng nhóm cột khỏi MHQc (T-029). Chỉ để mô tả, không đổi model cuối |
| `checks/` | Đối chiếu 20 dòng BCTN/ESG trong fact sheet với PDF gốc (T-009) |
| `phuong_an_A/` | Head 2 nhận thêm xác suất head 1 (T-030): không đạt, C1–C7 từ 98,0% xuống 89,0%, giữ fact sheet gốc |
| `test_h2/` | Chuẩn bị và chạy head 2 trên test một lần |

## Không được xoá khi live benchmark còn chạy

| Thư mục | Vì sao |
|---|---|
| `New_method_training/` | Task 21:00 và 06:30 chạy từ `Seperate_task/b2`; head 1 cần `models/` và `data/` |
| `Training_model/` | Head 2 lấy LoRA và code ở đây |
| `ground_truth_verify/` | Bước chấm C1–C7 của head 2 đọc `12_l2_audit.py` ở đây |
| `Capstone/Huong3/.cache/` | `HF_HOME`, chứa model gốc Qwen2.5 |
| `BCTC_Crawler/` | Giữ theo yêu cầu; còn dữ liệu chưa commit |

## Gộp file .md, 02/11/2026

`Final_Capstone` từ 259 còn 176 file `.md`: xoá 58 file trùng y hệt, gộp 7 nhóm cùng loại, bỏ hồ sơ nội bộ `_src/dossier`. Bản cũ vẫn còn trong lịch sử git của `main`. Thư mục chạy thật và 5 file báo cáo ở thư mục gốc giữ nguyên, nên `CHUONG_KET_QUA*.md` ở gốc là 3 file còn `04_report` là 1 file.
