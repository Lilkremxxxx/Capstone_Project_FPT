# Hướng dẫn tự cài và compile luận văn FinSTAR (LaTeX → PDF)

Mục tiêu: trên máy của mình, sửa file `.tex` rồi bấm một nút là ra `main.pdf`. Không cần Overleaf, không cần cài bộ LaTeX nặng (MiKTeX/TeX Live).

Công cụ dùng: **Tectonic** (một file chạy khoảng 30 MB, tự tải các gói LaTeX còn thiếu) + **VS Code** với extension **LaTeX Workshop** để sửa và xem PDF.

---

## Bước 0. Lấy thư mục luận văn

Giải nén `FinSTAR_Thesis_team.zip` ra một chỗ bất kỳ, ví dụ `D:\FinSTAR\`. Bạn sẽ có:

```
D:\FinSTAR\
├─ Last_dance_task.md          ← bảng chia việc
└─ Thesis\
   ├─ main.tex                 ← file gốc (KHÔNG sửa nếu chưa báo Bằng)
   ├─ build.bat                ← bấm đúp để compile
   ├─ HUONG_DAN_COMPILE.md     ← file này
   ├─ references.bib           ← tài liệu tham khảo
   ├─ Preamble\                ← bìa, lời cảm ơn, abstract
   ├─ Chapters\                ← 6 chương + 4 phụ lục (mỗi người sửa file của mình)
   ├─ Images\                  ← hình
   └─ FinSTAR_Thesis.pdf       ← bản PDF hiện tại để đối chiếu
```

> Nên để đường dẫn **không có dấu tiếng Việt** (ví dụ `D:\FinSTAR`, không dùng `D:\Tài liệu\...`).

## Bước 1. Cài Tectonic (tự động)

Trên **Windows 10/11**: bấm đúp `Thesis\build.bat`.

- Lần đầu: máy chưa có Tectonic thì file sẽ tự tải về `C:\Users\<tên bạn>\tools\tectonic\`, sau đó tự tải tiếp các gói LaTeX cần dùng. **Cần có mạng, mất khoảng 3–10 phút.** Cửa sổ đen hiện nhiều dòng `note: downloading ...` là bình thường.
- Khi thấy dòng `Done: ...\main.pdf` là xong. File `main.pdf` nằm ngay trong thư mục `Thesis`.
- Các lần sau: không cần mạng, mỗi lần compile khoảng 10–30 giây.

### Nếu bước tự tải bị lỗi (mạng chặn GitHub, máy cũ không có `curl`/`tar`)

Cài Tectonic bằng tay:

1. Mở trình duyệt, tải file: <https://github.com/tectonic-typesetting/tectonic/releases/download/tectonic%400.15.0/tectonic-0.15.0-x86_64-pc-windows-msvc.zip>
2. Tạo thư mục `C:\Users\<tên bạn>\tools\tectonic\` (gõ `%USERPROFILE%\tools\tectonic` vào thanh địa chỉ của File Explorer).
3. Giải nén file zip vào đó, sao cho có file `C:\Users\<tên bạn>\tools\tectonic\tectonic.exe`.
4. Bấm đúp lại `build.bat`.

### macOS / Linux

- macOS: `brew install tectonic`
- Linux: `curl --proto '=https' --tlsv1.2 -fsSL https://drop-sh.fullyjustified.net | sh` rồi chép file `tectonic` vào `~/.local/bin`
- Compile: mở Terminal trong thư mục `Thesis`, chạy `tectonic -X compile main.tex --outdir .`

## Bước 2. Cài VS Code + LaTeX Workshop (để sửa và xem PDF)

1. Tải VS Code: <https://code.visualstudio.com/> rồi cài bình thường.
2. Mở VS Code → bấm biểu tượng Extensions (hoặc `Ctrl+Shift+X`) → tìm **LaTeX Workshop** (tác giả James Yu) → **Install**.
3. **File → Open Folder…** → chọn **thư mục `Thesis`**. Phải mở cả thư mục, không mở lẻ từng file, vì cấu hình compile nằm trong `Thesis\.vscode\settings.json`.
4. Nếu VS Code hỏi "Do you trust the authors of the files in this folder?" thì chọn **Yes, I trust the authors**.

## Bước 3. Sửa và compile

1. Mở file chương của mình trong `Chapters\` (xem bảng ở `Last_dance_task.md`).
2. Sửa xong thì lưu (`Ctrl+S`).
3. Compile: **`Ctrl+Alt+B`**, hoặc bấm biểu tượng **TeX** ở thanh bên trái → **Build LaTeX project**. Chế độ tự compile mỗi lần lưu đang tắt cho đỡ chậm, nên phải bấm build.
4. Xem PDF: **`Ctrl+Alt+V`**. PDF mở thành một tab bên phải; mỗi lần build xong tab tự cập nhật.
5. Xem tiến trình hoặc lỗi: bấm biểu tượng TeX → **View Log messages**, hoặc mở tab **Output** và chọn kênh **LaTeX Compiler**.

Không muốn dùng VS Code thì vẫn có thể sửa `.tex` bằng Notepad++ rồi bấm đúp `build.bat` là ra `main.pdf`.

## Bước 4. Gửi lại phần đã sửa

Gửi cho Bằng **đúng các file `.tex` mình đã sửa** (giữ nguyên tên file) và vài dòng ghi chú đã sửa gì. Không gửi `main.pdf`.

---

## Lỗi hay gặp

| Hiện tượng | Cách xử lý |
|---|---|
| `BUILD FAILED` và có dòng `error: Chapters/Chapter 03 - Data processing:120: ...` | Lỗi nằm ở file đó, **dòng 120**. Hay gặp nhất: quên `\` trước `%`, `&`, `_`, `#`; thiếu `}`; gõ sai tên lệnh. Sửa xong build lại. |
| `Undefined control sequence` | Gõ sai tên lệnh LaTeX (ví dụ `\textbff`). |
| Trong PDF có `??` thay cho số hình hoặc bảng | Nhãn `\ref{...}` sai tên hoặc nhãn đã bị xoá. Kiểm tra lại tên trong `\label{...}`. |
| Trong PDF có `[?]` thay cho trích dẫn | Key trong `\cite{...}` không có trong `references.bib`. Không tự thêm bib; báo Bằng. |
| Ctrl+Alt+B báo `'build.bat' is not recognized` | Có thể bạn mở sai thư mục. Phải mở đúng thư mục `Thesis` (có file `build.bat` ở ngoài cùng). |
| Lỗi `Permission denied` khi ghi `main.pdf` | `main.pdf` đang mở trong một trình đọc PDF khác (Adobe, Foxit). Đóng nó lại rồi build lại. |
| Chữ tiếng Việt bị mất dấu trong PDF | Không xảy ra với `build.bat` (Tectonic). Nếu bạn tự compile bằng pdfLaTeX, hãy dùng `build.bat`. |
| Lần đầu chạy rất lâu hoặc báo lỗi mạng | Tectonic đang tải gói LaTeX. Kiểm tra mạng, tắt VPN chặn GitHub, rồi chạy lại. Gói đã tải sẽ không tải lại. |
| Muốn dùng Overleaf | Upload cả thư mục `Thesis` (dạng zip). File `latexmkrc` đã chọn sẵn XeLaTeX. Bản free có thể quá thời gian compile vì luận văn dài khoảng 110 trang, nên ưu tiên compile trên máy. |

## Quy tắc khi sửa (nhắc lại)

- Chỉ sửa file của phần mình. Không sửa `main.tex`, `references.bib`, `Preamble/titlepage.tex` khi chưa báo.
- Không đổi số liệu nếu không có nguồn; thấy số nghi sai thì ghi chú lại.
- Viết tiếng Anh, dùng dấu chấm thập phân (0.520).
- Ký tự đặc biệt: `\%`, `\&`, `\_`, `\#`. Gạch ngang khoảng số: `2020--2024`.
