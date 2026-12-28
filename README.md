# Project_I_OMR: Chấm phiếu trắc nghiệm tự động

Bài tập Project I. Sinh viên: Hoàng Đặng Xuân Mỹ, MSSV: 202416295

Chương trình đọc ảnh chụp hoặc scan phiếu trả lời trắc nghiệm (4 lựa chọn A/B/C/D, 1 đáp án đúng), so với đáp án chuẩn và tính điểm. Dự án dùng xử lý ảnh cổ điển với OpenCV, không huấn luyện mô hình; giao diện demo dùng Gradio.

- **Đầu vào:** ảnh phiếu đã tô và file đáp án chuẩn.
- **Đầu ra:** điểm số và ảnh phiếu được đánh dấu câu đúng (xanh lá), câu sai (đỏ), câu cần xem lại (vàng).

## Quy trình xử lý

```text
Ảnh phiếu
 → ảnh xám
 → căn chỉnh về template (SIFT hoặc ORB → homography + RANSAC)
 → làm mờ Gaussian → ngưỡng thích nghi (mực = đen, giấy = trắng)
 → tính tỷ lệ mực trong từng ô theo layout.json
 → phân loại từng câu
 → chấm điểm → vẽ kết quả       
```

SIFT là phương pháp chính. Nếu kết quả không hợp lệ (ít hơn 20 cặp điểm khớp, các điểm không trải đều trên phiếu, hoặc hình dạng phiếu bất thường) thì thử ORB. Cả hai không đạt thì chương trình báo lỗi và yêu cầu chụp lại.

## Yêu cầu đối với ảnh đầu vào

### Bắt buộc

| Tiêu chí | Quy ước |
|---|---|
| Mẫu phiếu | Đúng mẫu `templates/template.png`: 40 câu, chia 3 cột (1–17, 18–34, 35–40). Mẫu khác sẽ không đọc được |
| Số phiếu | Mỗi ảnh chứa đúng 1 phiếu |
| Định dạng | `.jpg` hoặc `.png`, ảnh màu hoặc đen trắng. Ảnh `.heic` cần đổi sang `.jpg` trước |
| Vùng nhìn thấy | Đủ 40 câu, không bị che hay cắt mất. Nên chụp đủ 4 mép giấy |
| Mặt giấy | Phẳng, không gấp, cong hay nhàu, vì homography chỉ đúng với mặt phẳng |
| Chiều ảnh | Không được lật gương (ảnh selfie). |

### Cách tô phiếu

- Tô kín và đậm 1 ô cho mỗi câu, bằng bút chì hoặc bút mực tối màu.
- Không đánh dấu tick, gạch chéo hay khoanh tròn.
- Muốn đổi đáp án thì tẩy sạch ô cũ. Ô bị gạch bỏ vẫn có thể được tính là đã tô.

### Cách phân loại từng câu

Tỷ lệ mực là phần pixel mực trong hình tròn bằng 70% bán kính ô, để bỏ qua viền in sẵn. Xét lần lượt từ trên xuống:

| Trạng thái | Điều kiện | Ý nghĩa |
|---|---|---|
| `BLANK` | Ô đậm nhất < 0,5 | Bỏ trống |
| `MULTIPLE` | Ô đậm thứ hai ≥ 0,5 và ≥ 60% ô đậm nhất | Tô nhiều ô |
| `AMBIGUOUS` | Ô đậm nhất < 0,65 | Tô không rõ, cần xem lại |
| `VALID` | Còn lại | Hợp lệ |

Theo thiết kế, chỉ câu `VALID` và khớp đáp án mới được tính điểm. Các ngưỡng nằm trong `src/config.py`.

### Hạn chế hiện tại

- Chưa đọc số báo danh và mã đề; người dùng tự chọn file đáp án.
- Ảnh căn chỉnh không đạt sẽ bị từ chối, nhưng ngưỡng kiểm tra mới được thử trên ảnh giả.
- Chưa xác định giới hạn về độ phân giải, góc chụp, độ nét và ánh sáng của ảnh đầu vào.

## File đáp án

Đặt trong `answer_keys/`, đủ 40 câu, mỗi câu một chữ in hoa A, B, C hoặc D:

```json
{"1": "B", "2": "A", "3": "B", "...": "..."}
```

`de_01.json` hiện là đáp án mẫu để thử chương trình.

## Cài đặt

Đã chạy với Python 3.12 trên Windows.

```powershell
git clone https://github.com/clementiny/Project_I_OMR.git
cd Project_I_OMR
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Cách dùng

**Giao diện web:** chạy lệnh dưới rồi mở địa chỉ hiện ở terminal (thường là http://127.0.0.1:7860).

```powershell
python app.py
```

**Dòng lệnh:** chấm một ảnh và lưu ảnh kết quả.

```powershell
python -m src.pipeline phieu.jpg answer_keys/de_01.json ket_qua.jpg
```

**Ảnh thử:** `data/samples/phieu_gia.jpg` là phiếu giả do `scripts/make_sample.py` tạo, chấm với `de_01.json` được 9/10.

**Kiểm thử:**

```powershell
python -m unittest tests.test_grade tests.test_pipeline -v
```

**Notebook:** `notebooks/` minh họa từng bước (01 căn chỉnh, 02 tọa độ ô, 03 chấm điểm, 04 đánh giá) bằng cách gọi hàm trong `src/` và `scripts/`; chương trình không phụ thuộc vào notebook. Mở bằng VS Code hoặc Jupyter, cần cài thêm kernel:

```powershell
pip install ipykernel
```

**Đánh giá trên ảnh thật:** đặt ảnh vào thư mục con của `data/test_sets/`, ghi nhãn vào `labels.csv` theo hướng dẫn ở đầu file `scripts/evaluate.py`, rồi chạy:

```powershell
python scripts/evaluate.py
```

Khi đổi mẫu phiếu, thay `templates/template.png`, sửa các hằng số đầu file `scripts/measure_layout.py` và `N_QUESTIONS` trong `src/config.py`, rồi đo lại tọa độ:

```powershell
python scripts/measure_layout.py
```

## Cấu trúc thư mục

```text
Project_I_OMR/
├── app.py                     # giao diện Gradio
├── requirements.txt
├── src/
│   ├── config.py              # đường dẫn, số câu, các ngưỡng
│   ├── preprocess.py          # ảnh xám, làm mờ, ngưỡng thích nghi
│   ├── align.py               # SIFT/ORB, ghép điểm, homography, warp
│   ├── layout.py              # đọc và kiểm tra layout.json, đáp án
│   ├── bubbles.py             # tỷ lệ mực, phân loại từng câu
│   ├── grade.py               # tính điểm
│   ├── visualize.py           # vẽ kết quả lên phiếu
│   └── pipeline.py            # nối các bước
├── scripts/
│   ├── measure_layout.py      # đo tọa độ ô từ template, sinh layout.json
│   ├── make_sample.py         # tạo ảnh phiếu giả để thử
│   └── evaluate.py            # đánh giá trên data/test_sets
├── templates/
│   ├── template.png           # phiếu trống, 1653×2339 px
│   └── layout.json            # tâm và bán kính 160 ô, đơn vị pixel
├── answer_keys/
│   └── de_01.json             # đáp án mẫu
├── data/
│   ├── samples/               # ảnh mẫu để demo
│   └── test_sets/             # ảnh đánh giá theo điều kiện chụp, labels.csv
├── notebooks/                 # ghi chú và thử nghiệm từng bước
├── tests/                     # kiểm thử
└── reports/                   # báo cáo, hình và bảng kết quả
```

## Hướng phát triển

Các hướng có thể bổ sung sau khi hoàn thiện dự án:

- Đo giới hạn của ảnh đầu vào (độ phân giải, góc nghiêng, độ mờ, ánh sáng) bằng code thử nghiệm và ảnh chụp thật, từ đó đưa ra khuyến nghị chụp ảnh cho người dùng.
- Đọc số báo danh và mã đề để tự chọn file đáp án.

## Kết quả

Chưa có số liệu trên ảnh chụp thật. Bảng độ chính xác theo từng điều kiện chụp sẽ được bổ sung sau bước đánh giá.
