Bàn giao ngữ cảnh: Project_I_OMR (cập nhật 27/12/2026)
Câu mở đầu cho chat mới: "Đọc HANDOFF.md và PLAN.md, giúp tôi làm tiếp từ mục Việc tiếp theo." (đính kèm cả 2 file)

Project
Repo: https://github.com/clementiny/Project_I_OMR
Chấm trắc nghiệm 4 đáp án (1 đáp án đúng) bằng OpenCV + Gradio. Input: ảnh phiếu đã tô. Output: ảnh đánh dấu đúng/sai và điểm.
Hạn: trong 3 ngày tính từ 27/12/2026. Code bằng Copilot trên VS Code.
Yêu cầu vận dụng slide IT5409 (Ch1-2, 3.1, 4.1, 4.2, 5).
Cách trả lời mong muốn
Tiếng Việt, ngắn gọn, có cấu trúc kỹ thuật.
Giải thích chi tiết lý do cho mỗi đề xuất.
Quyết định đã chốt
Căn chỉnh: SIFT chính, ORB dự phòng và so sánh; không dùng marker góc.
Một mẫu phiếu; ô tròn; dùng ảnh PNG phiếu mẫu có sẵn, đo tọa độ bằng click (chưa gửi ảnh, số câu theo phiếu).
Không train mô hình: xử lý ảnh cổ điển, fill_ratio và ngưỡng.
Ảnh giả để code/debug; ảnh in, tô tay, chụp thật để đánh giá.
Tiến độ (theo lần kiểm tra GitHub gần nhất, commit 4362780)
Đã có: PLAN.md bản SIFT/ORB (chưa thấy trên repo).
src/preprocess.py: lỗi, cần cv2.adaptiveThreshold (blockSize 51), không phải cv2.threshold.
src/align.py: homography ngược chiều, SIFT dùng sai matcher và biến chưa khai báo, không return.
Rỗng: config, layout, bubbles, grade, visualize, pipeline, app.py.
Chưa có: template.png, layout.json, đáp án, ảnh test, tests, reports.
Việc tiếp theo
PLAN 1.1: config và sửa preprocess.
PLAN 1.2: đặt template.png, đo ra layout.json, tạo de_01.json; in 8-10 phiếu.
PLAN 1.3: viết lại align; thử ngay 2-3 ảnh chụp thật.
PLAN ngày 2-3: đọc ô, chấm, pipeline, Gradio, đánh giá, báo cáo.