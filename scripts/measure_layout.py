"""Do toa do cac o tron tren phieu mau va ghi ra templates/layout.json.

Chay tu thu muc goc cua project:  python scripts/measure_layout.py
Chi can chay lai khi doi templates/template.png.
"""
import json
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "templates" / "template.png"
LAYOUT = ROOT / "templates" / "layout.json"
CHECK_IMG = ROOT / "reports" / "figures" / "layout_check.png"

# thong tin nhin tu phieu mau
CHOICES = "ABCD"
ROWS_PER_BLOCK = [17, 17, 6]  # cau 1-17, 18-34, 35-40
ANSWER_TOP = 1130             # phan tra loi nam duoi y nay (bo qua so bao danh, ma de)
R_MIN, R_MAX = 12, 22         # khoang ban kinh hop le (px)


def find_circles(gray):
  # 1. tach muc (toi) khoi giay (sang)
  ink = (gray < 128).astype(np.uint8)
  # 2. lan theo duong vien cua moi hinh
  contours, _ = cv2.findContours(ink, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)

  # 3. chi giu hinh tron: dien tich that gan bang dien tich hinh tron bao quanh
  circles = []
  for c in contours:
    (x, y), r = cv2.minEnclosingCircle(c)
    if y < ANSWER_TOP or not R_MIN < r < R_MAX:
      continue
    if cv2.contourArea(c) < 0.88 * np.pi * r * r:
      continue
    # moi o co vien ngoai va vien trong -> tam trung nhau, chi giu 1
    if any(np.hypot(x - cx, y - cy) < 5 for cx, cy, _ in circles):
      continue
    circles.append((x, y, r))
  return circles


def group_questions(circles):
  # 4a. xep theo x, x nhay xa hon 10 px thi sang cot moi
  columns = []
  for c in sorted(circles):
    if not columns or c[0] - columns[-1][-1][0] > 10:
      columns.append([])
    columns[-1].append(c)

  n = len(CHOICES)
  expected = [rows for rows in ROWS_PER_BLOCK for _ in range(n)]
  found = [len(col) for col in columns]
  if found != expected:
    raise ValueError(f"So o moi cot khong khop: can {expected}, tim thay {found}")

  # 4b. cu 4 cot la 1 khoi A B C D; trong cot xep theo y de ra thu tu cau
  questions = []
  for i in range(0, len(columns), n):
    block = [sorted(col, key=lambda c: c[1]) for col in columns[i:i + n]]
    for row in zip(*block):
      bubbles = {k: [round(v) for v in c] for k, c in zip(CHOICES, row)}
      questions.append({"id": len(questions) + 1, "bubbles": bubbles})
  return questions


def save_layout(size, questions):
  # 5. ghi file, moi cau 1 dong cho de doc
  rows = ",\n".join("    " + json.dumps(q) for q in questions)
  text = f'{{\n  "size": {json.dumps(size)},\n  "questions": [\n{rows}\n  ]\n}}\n'
  LAYOUT.write_text(text, encoding="utf-8", newline="\n")


def save_check_image(gray, questions):
  # ve vong do len phieu de kiem tra bang mat
  img = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
  for q in questions:
    for x, y, r in q["bubbles"].values():
      cv2.circle(img, (x, y), r, (0, 0, 255), 2)
  CHECK_IMG.parent.mkdir(parents=True, exist_ok=True)
  cv2.imwrite(str(CHECK_IMG), img)


def main():
  gray = cv2.imread(str(TEMPLATE), cv2.IMREAD_GRAYSCALE)
  if gray is None:
    raise FileNotFoundError(f"Khong doc duoc {TEMPLATE}")
  height, width = gray.shape
  circles = find_circles(gray)
  questions = group_questions(circles)
  save_layout([width, height], questions)
  save_check_image(gray, questions)
  print(f"Tim thay {len(circles)} o tron, {len(questions)} cau -> {LAYOUT}")


if __name__ == "__main__":
  main()
