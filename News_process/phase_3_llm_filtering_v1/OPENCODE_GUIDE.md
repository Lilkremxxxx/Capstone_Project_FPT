# 🚀 Hướng Dẫn Chạy Xử Lý Tin Tức Song Song Với OpenCode

Dự án đã được phân vùng dữ liệu để **Antigravity** và **OpenCode** có thể chạy song song độc lập mà không bị trùng bài hay xung đột ghi đè dữ liệu.

---

## 1. 📂 Phân Chia Dữ Liệu

| Tiến trình | File Đầu Vào (Pending) | File Kết Quả (Output) | Số Lượng Phân Bổ |
| :--- | :--- | :--- | :--- |
| **Antigravity (DeepSeek + Gemini)** | `data/news_links_antigravity.parquet` | `data/processed_news.jsonl` | **29,004 bài** |
| **OpenCode (Free Models / Zen / DeepSeek)** | `data/news_links_opencode.parquet` | `data/processed_news_opencode.jsonl` | **29,004 bài** |

---

## 2. ⚡ Cách Chạy Bằng OpenCode

Chúng tôi đã chuẩn bị sẵn script chạy chuyên dụng [`scripts/process_news_opencode.py`](file:///home/zafkiel/Workspace/CapstoneProject/scripts/process_news_opencode.py).

### Cách 1: Chạy trực tiếp qua Terminal của OpenCode

Trong cửa sổ OpenCode, bạn mở terminal và chạy lệnh:

```bash
# Kích hoạt môi trường conda capstone
conda activate capstone

# Chạy runner của OpenCode (mặc định dùng DeepSeek hoặc model bạn chỉ định)
python scripts/process_news_opencode.py --concurrency 10
```

Nếu bạn dùng một provider hoặc proxy miễn phí khác trong OpenCode (như OpenRouter, Ollama, hoặc Local Gateway):
```bash
python scripts/process_news_opencode.py \
  --base-url "https://api.your-provider.com/v1" \
  --api-key "your_api_key_or_free_token" \
  --model "tên_model_miễn_phí" \
  --concurrency 10
```

### Cách 2: Giao việc cho Agent OpenCode xử lý qua Chat Prompt

Nếu bạn dùng giao diện chat của OpenCode và muốn Agent của OpenCode tự chạy script này:

```text
Hãy đọc file scripts/process_news_opencode.py và chạy script này trong background để xử lý danh sách bài báo trong data/news_links_opencode.parquet. 
Sử dụng model [Tên model bạn chọn] với concurrency 10. Hãy báo cáo tiến độ khi hoàn thành.
```

---

## 3. 🔄 Tự Động Gộp Dữ Liệu (Merge Kết Quả)

Bất cứ lúc nào (hoặc sau khi OpenCode chạy xong một đợt), bạn chỉ cần chạy lệnh sau để gộp toàn bộ kết quả của OpenCode vào Master Dataset:

```bash
python scripts/process_news_opencode.py --merge
```

Lệnh này sẽ:
1. Đọc toàn bộ bài từ `data/processed_news.jsonl` (của Antigravity).
2. Đọc toàn bộ bài từ `data/processed_news_opencode.jsonl` (của OpenCode).
3. Tự động loại bỏ trùng lặp URL.
4. Ghi đè cập nhật an toàn vào file tổng kết chuẩn của dự án: [`data/processed_news.parquet`](file:///home/zafkiel/Workspace/CapstoneProject/data/processed_news.parquet).

---

## 4. 🛡️ Cơ Chế An Toàn
* **Zero Data Loss:** Mỗi bài sau khi được AI tóm tắt sẽ lập tức được `flush()` ghi xuống đĩa ngay, không lo mất dữ liệu nếu dừng đột ngột.
* **Resumable (Tự động tiếp tục):** Nếu bạn bấm dừng hoặc khởi động lại, script tự động đọc file jsonl và bỏ qua các link đã xử lý xong.
