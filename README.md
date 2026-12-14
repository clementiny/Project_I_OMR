# Project_I_OMR
Bài tập Project I của sinh viên Hoàng Đặng Xuân Mỹ - MSSV: 202416295

Ứng dụng chấm điểm trắc nghiệm (mẫu câu trắc nghiệm 4 đáp án, chỉ chọn 1 đáp án đúng) tự động, sử dụng opencv và gradio để tạo demo

Input: Ảnh phiếu trắc nghiệm của người điền, định dạng màu hoặc đen trắng
Output: Ảnh phiếu trắc nghiệm của người điền sau khi được đánh dấu các câu đúng (xanh lá), câu sai (đỏ), kèm điểm số. 

## Cài đặt
pip install -r requirements.txt

## Cách chạy
python app.py

## Cấu trúc thư mục

```text
Project_I_OMR/
├── README.md                  # mô tả, cách cài, cách chạy demo, kết quả
├── requirements.txt           # opencv-python, numpy, matplotlib, gradio
├── .gitignore
├── app.py                     # Gradio demo (mục 4), chạy: python app.py
│
├── src/
│   ├── __init__.py
│   ├── config.py              # hằng số: threshold, số câu, số đáp án, đường dẫn
│   ├── preprocess.py          # mục 1: grayscale, blur, threshold
│   ├── align.py               # mục 1: ORB/SIFT, match, homography, warp
│   ├── layout.py              # mục 2: đọc/ghi tọa độ ô đáp án (layout.json)
│   ├── bubbles.py             # mục 3: cắt ROI, mask, fill_ratio, phân loại
│   ├── grade.py               # mục 3: so đáp án chuẩn, tính điểm
│   ├── visualize.py           # mục 3: vẽ viền xanh/đỏ/vàng lên phiếu
│   └── pipeline.py            # nối các bước: ảnh vào → điểm + ảnh chấm ra
│
├── templates/
│   ├── template.png           # phiếu mẫu không tô
│   └── layout.json            # tọa độ tương đối từng câu/lựa chọn
│
├── answer_keys/
│   └── de_01.json             # đáp án chuẩn, tách khỏi ảnh template
│
├── data/
│   ├── samples/               # vài ảnh mẫu nhỏ để demo
│   └── test_sets/
│       ├── scan_chuan/
│       ├── chup_nghieng/
│       ├── thieu_sang/
│       ├── but_chi_vs_bi/
│       └── labels.csv         # đáp án thật từng ảnh, để đánh giá (mục 5)
│
├── notebooks/
│   ├── 01_preprocess_align.ipynb
│   ├── 02_template_layout.ipynb
│   ├── 03_bubble_grading.ipynb
│   └── 04_evaluation.ipynb    # mục 5: độ chính xác, bảng so sánh
│
├── tests/
│   └── test_grade.py          # test nhỏ cho fill_ratio, grade
│
└── reports/
    ├── figures/               # ảnh keypoints, matches, overlay kết quả
    └── results.csv
```

## Kết quả