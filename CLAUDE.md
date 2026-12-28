# Project_I_OMR

Chấm phiếu trắc nghiệm 40 câu (A/B/C/D) bằng OpenCV cổ điển, demo Gradio. Đồ án sinh viên: code phải đơn giản để người viết giải thích được. Mô tả đầy đủ ở `README.md`, kế hoạch ở `PLAN.md` (khi khác nhau, tin code và README).

## Lệnh

Chạy từ thư mục gốc, dùng Python trong `.venv`:

```powershell
.venv\Scripts\python.exe -m unittest tests.test_grade tests.test_pipeline -v   # luôn chạy sau khi sửa code
.venv\Scripts\python.exe scripts/measure_layout.py         # sinh lại layout.json, chỉ khi đổi template.png
```

## Cấu trúc

Luồng xử lý, mỗi bước một file trong `src/`:

`pipeline.run` gọi lần lượt: `align.align` (thử SIFT rồi ORB qua `img_align`) → `preprocess.preprocess` → `bubbles.read_sheet` → `grade.grade` → `visualize.draw`

- `src/config.py`: đường dẫn, số câu, ngưỡng. Không viết cứng các giá trị này ở file khác.
- `src/layout.py`: đọc và kiểm tra `templates/layout.json`, `answer_keys/*.json`.
- `app.py`: giao diện Gradio, chỉ gọi `pipeline.run`.
- `scripts/evaluate.py`: đánh giá theo `data/test_sets/labels.csv`. Chưa có ảnh thật nên chưa có số liệu.
- `data/test_sets/`: ảnh chụp thật theo điều kiện chụp. `scripts/`: công cụ phụ. `reports/`: kết quả.

## Quy ước dễ sai

- **Màu:** OpenCV dùng BGR, Gradio dùng RGB. Đổi RGB → BGR khi nhận ảnh từ Gradio, đổi lại khi hiển thị.
- **Kênh:** `img_align` nhận ảnh xám, `preprocess` nhận ảnh BGR. Giữa hai bước cần `cvtColor(..., COLOR_GRAY2BGR)`.
- **Ảnh nhị phân:** mực = 0, giấy = 255 (ngược với PLAN.md).
- **Tọa độ:** `layout.json` tính theo pixel của `template.png` (1653×2339). Không resize hay cắt template.
- `img_align` mặc định vẽ hình matplotlib: truyền `show=False` khi không cần xem.

## Cách làm việc

- Trả lời bằng tiếng Việt, ngắn gọn, giải thích lý do. Giải thích cơ chế của hàm OpenCV mới dùng.
- Sửa tối thiểu code gốc của người dùng. Thụt lề 2 dấu cách, comment tiếng Việt không dấu.
- Việc lớn (như `app.py`): lập kế hoạch và chờ duyệt trước khi viết.
- Xong mỗi bước: báo lúc nên commit, đưa lệnh `git add` và commit message. Người dùng tự commit và push.
- Nói rõ file cần làm tiếp và bước nào cần ảnh chụp thật.
- Không ghi số liệu vào README nếu repo chưa có code chứng minh.
