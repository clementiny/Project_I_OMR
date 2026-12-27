# Kế hoạch 3 ngày hoàn thành Project_I_OMR

## Cách dùng với Copilot

1. Chép file này vào thư mục gốc của repo.
2. Trong Copilot Chat, gõ `#file:PLAN.md` kèm file đang sửa, rồi dán prompt của từng bước.
3. Mỗi lần chỉ làm 1 bước. Đạt phần **Kiểm tra** thì commit, rồi mới sang bước sau.

## Hiện trạng repo

| Thành phần | Trạng thái |
|---|---|
| `src/preprocess.py` | Lỗi khi chạy: gọi `cv2.threshold` với 6 tham số, đúng ra là `cv2.adaptiveThreshold` |
| `src/align.py` | SIFT dùng biến chưa khai báo và matcher Hamming (SIFT cần L2); homography bị ngược chiều; không `return` |
| `config, layout, bubbles, grade, visualize, pipeline, app.py` | Rỗng |
| Phiếu mẫu, `layout.json`, đáp án, ảnh test, `tests/`, `reports/` | Chưa có trên GitHub |

## Pipeline

```text
Ảnh chụp/scan
 → grayscale + khử nhiễu
 → SIFT keypoint + ratio test + RANSAC             [dự phòng: ORB]
 → homography + warp về kích thước template
 → cân bằng chiếu sáng → nhị phân (ink = trắng) → morphology opening
 → cắt ROI theo layout.json → mask tròn → fill_ratio
 → VALID / BLANK / MULTIPLE / AMBIGUOUS
 → chấm điểm → vẽ overlay → Gradio
```

Căn chỉnh chạy trên ảnh **xám**, nhị phân hóa **sau khi** warp. Không dùng marker góc: SIFT là cách chính, ORB là dự phòng và để so sánh.

**Lý do:** phiếu không cần sửa để thêm marker, xử lý được ảnh xoay, và đúng với kiến thức Ch4.2. SIFT làm chính vì trong thử nghiệm giả lập nó lệch ít hơn ORB (tối đa 0.4 px so với 3.9 px, trên 8 ảnh). Đây chưa phải ảnh chụp thật, nên bước 3.2 phải kiểm chứng lại.

**Rủi ro:** lưới ô lặp lại dễ gây ghép nhầm. Phiếu mẫu có nhiều chữ và khung khác nhau, trải đến các góc thì khớp tốt hơn.

## Kiến thức slide dùng ở đâu

| Bước | Kiến thức | Slide |
|---|---|---|
| Đọc ảnh | Ảnh số, grayscale, không gian màu | Ch1-2 |
| Tăng cường | Histogram, gamma, cân bằng histogram cục bộ (CLAHE) | Ch3.1 Enhancement |
| Lọc, làm sạch | Gaussian, median, opening/closing, connected components, mask | Ch3.1 Filtering, Enhancement |
| Tìm ô tròn (khi dùng phiếu có sẵn) | Gradient, Canny, Hough, RANSAC | Ch4.1 |
| Căn chỉnh | SIFT/ORB, ratio test, RANSAC, biến đổi giữa 2 tập điểm | Ch4.2 |
| Phân đoạn mực | Otsu, ngưỡng thích nghi | Ch5 |

---

## Ngày 1: phiếu mẫu, tiền xử lý, căn chỉnh

### 1.1 Config và sửa preprocess
> Viết `src/config.py`: N_QUESTIONS (theo phiếu), CHOICES="ABCD" (kích thước trang và bán kính ô đọc từ layout.json), T_BLANK=0.25, T_SECOND_RATIO=0.6, T_CONFIDENT=0.45, đường dẫn dùng pathlib.
> Sửa `src/preprocess.py` thành các hàm thuần: `to_gray(img_bgr)`, `denoise(gray, method="gaussian")` (kernel 5x5, có tùy chọn median và bilateral), `normalize_illumination(gray)` (chia ảnh cho nền ước lượng bằng Gaussian blur sigma lớn), `binarize(gray, method="adaptive")` dùng cv2.adaptiveThreshold với THRESH_BINARY_INV, blockSize=51, C=10, hoặc Otsu; `clean(binary)` dùng opening 3x3.

**Kiểm tra:** ô tô kín phải trắng đặc. Nếu bị rỗng ruột thì tăng `blockSize` (phải lớn hơn đường kính ô).

### 1.2 Phiếu mẫu có sẵn → layout
Đặt ảnh PNG phiếu **trống** (phẳng, rõ, đủ 4 mép) vào `templates/template.png`. Không resize hay cắt ảnh sau khi đã đo.

> Viết `scripts/measure_layout.py`: mở `templates/template.png` (thu nhỏ khi hiển thị nếu lớn, quy tọa độ click về ảnh gốc). Với mỗi khối câu, nhập số câu đầu, số câu trong khối; người dùng click tâm ô A câu đầu, tâm ô D câu đầu, tâm ô A câu cuối, và 1 điểm trên viền ô (lấy bán kính). Nội suy đều ra mọi ô. Lưu `templates/layout.json` dạng `{"size":[w,h],"questions":[{"id":1,"bubbles":{"A":[x,y,r],...}}]}` và lưu ảnh vẽ chồng mọi vòng tròn vào `reports/figures/layout_check.png`.
> Viết `src/layout.py`: `load_layout(path)`, `load_answer_key(path)`, kiểm tra đủ số câu. Tạo `answer_keys/de_01.json` dạng `{"1":"A",...}`.

Khối = một nhóm câu cách đều nhau. Nếu cứ 5 câu lại có khoảng trống thì mỗi nhóm 5 câu là một khối. Số câu lấy theo phiếu, sửa N_QUESTIONS cho khớp.

**Kiểm tra:** trong `layout_check.png`, mọi vòng vẽ trùng ô in sẵn.

**Việc làm tay ngay hôm nay:** in 8–10 phiếu từ template.png, tô đủ các trường hợp (đúng, sai, trống, 2 ô, tô nhạt, chì, bút bi).

### 1.3 Căn chỉnh
> Viết lại `src/align.py`, không vẽ plot trong hàm.
> `align_by_features(gray, template_gray, detector="sift")`: SIFT_create(5000) dùng NORM_L2, ORB_create(5000) dùng NORM_HAMMING; knnMatch(desc_scan, desc_template, k=2), ratio test 0.75; findHomography(pts_scan, pts_template, RANSAC, 5.0); warpPerspective về kích thước template, borderValue trắng. Trả về ảnh warp, H, số inlier, lỗi reprojection trung bình, tên detector.
> `is_valid(H, inliers, pts_inlier, size)`: ít nhất 20 inlier, inlier trên template có mặt ở cả 4 góc phần tư, 4 góc template chiếu ngược về ảnh tạo thành tứ giác lồi.
> `align(gray, template_gray)`: thử SIFT; nếu không hợp lệ thì thử ORB; cả hai thất bại thì raise AlignmentError với thông báo dễ hiểu.

**Vì sao cần `is_valid`:** RANSAC vẫn có thể trả về một homography sai. Kiểm tra này chặn việc chấm điểm trên ảnh căn lệch. Ngưỡng 20 inlier là giá trị khởi đầu.
**Kiểm tra:** chồng ảnh đã warp lên template (`cv2.addWeighted`), vòng tròn ở cả 4 góc lệch không quá vài pixel. Lưu hình vào `reports/figures/`.

---

## Ngày 2: đọc ô, chấm điểm, nối pipeline

### 2.1 Đọc ô
> Viết `src/bubbles.py`: `fill_ratio(binary, x, y, r)` chỉ đếm pixel trắng trong mask tròn bán kính 0.7*r (bỏ viền in sẵn). `classify(ratios: dict)` trả về (status, choice): max < T_BLANK là BLANK; ô thứ hai >= T_BLANK và >= T_SECOND_RATIO*max là MULTIPLE; max < T_CONFIDENT là AMBIGUOUS; còn lại VALID. `read_sheet(binary, layout)` trả về kết quả và ratios của từng câu.

**Kiểm tra:** vẽ histogram mọi `fill_ratio` của ảnh thật. Đặt `T_BLANK` vào khoảng trống giữa nhóm ô trống và nhóm ô tô, ghi hình vào báo cáo.

### 2.2 Chấm điểm và overlay
> Viết `src/grade.py`: `grade(results, key)` chỉ tính đúng khi status VALID và choice khớp; trả về score thang 10, số đúng/sai/trống/cần xem lại, chi tiết từng câu.
> Viết `src/visualize.py`: `draw(warped_gray, layout, results, key)` trả về ảnh BGR: xanh lá = chọn đúng; đỏ = chọn sai kèm chấm xanh ở đáp án đúng; vàng = BLANK/MULTIPLE/AMBIGUOUS; ghi điểm ở đầu phiếu.
> Viết `tests/test_grade.py` (pytest) cho fill_ratio, classify (đủ 4 trạng thái) và grade, dùng ảnh tổng hợp.

### 2.3 Pipeline
> Viết `src/pipeline.py`: `run(img_bgr, key_path, debug=False)` gọi lần lượt to_gray, denoise, align, normalize_illumination, binarize, clean, read_sheet, grade, draw. Trả về dict gồm overlay, score, details, align_method, và ảnh trung gian khi debug. Thêm CLI: `python -m src.pipeline <ảnh> <đáp án>`.

**Kiểm tra:** chạy hết các phiếu đã in, không crash, kết quả khớp mắt thường.

---

## Ngày 3: demo, đánh giá, báo cáo

### 3.1 Gradio
> Viết `app.py` bằng gradio Blocks: upload ảnh, chọn file trong answer_keys, nút Chấm; hiển thị overlay, điểm, bảng từng câu. Nhớ đổi RGB sang BGR trước khi gọi pipeline và đổi lại khi hiển thị. Lỗi căn chỉnh thì hiện thông báo dễ hiểu.

### 3.2 Đánh giá
Chụp mỗi phiếu theo 4 điều kiện: scan/chụp thẳng, nghiêng 15–30°, thiếu sáng hoặc có bóng, tô chì nhạt và bút bi.

> Viết `scripts/evaluate.py`: đọc `data/test_sets/labels.csv` (cột: filename, condition, answers; answers là chuỗi N_QUESTIONS ký tự A/B/C/D, `-` là trống, `M` là tô nhiều). Tính theo từng condition: tỷ lệ căn chỉnh thành công, độ chính xác theo câu, theo phiếu, precision/recall của MULTIPLE; so sánh SIFT với ORB (thời gian, tỷ lệ thành công), adaptive với Otsu. Ghi `reports/results.csv` và biểu đồ.

### 3.3 Hoàn thiện
- README: ảnh demo, bảng kết quả, hạn chế, cách chạy.
- Báo cáo: pipeline, lý do chọn từng phương pháp (dùng bảng slide ở trên), kết quả, ca thất bại.
- Commit vài ảnh mẫu vào `data/samples/`, không có thông tin cá nhân.
- Clone lại vào thư mục mới, `pip install -r requirements.txt`, chạy thử.

## Nếu bị trễ, cắt theo thứ tự
1. 4 notebook riêng: chỉ giữ 1 notebook minh họa gọi hàm từ `src/`.
2. Biểu đồ so sánh SIFT/ORB (vẫn giữ ORB làm dự phòng và một bảng số).
3. Trạng thái AMBIGUOUS (giữ VALID, BLANK, MULTIPLE).

Không cắt: căn chỉnh, đọc ô, chấm điểm, demo, bảng đánh giá.