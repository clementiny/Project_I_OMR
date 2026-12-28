"""Cham 1 phieu tu dong lenh, chay tu thu muc goc cua project:
  python -m src.pipeline <anh> <dap an> [anh ket qua]
"""
import sys

import cv2
import numpy as np

from src.align import AlignmentError, align
from src.bubbles import read_sheet
from src.config import TEMPLATE_PATH
from src.grade import grade
from src.layout import load_answer_key, load_layout
from src.preprocess import preprocess
from src.visualize import draw


# cv2.imread khong doc duoc duong dan co dau tieng Viet tren Windows
# nen doc file thanh mang byte roi giai ma
def read_image(path, flag=cv2.IMREAD_COLOR):
  data = np.fromfile(path, dtype=np.uint8)
  img = cv2.imdecode(data, flag) if data.size else None
  if img is None:
    raise ValueError(f"Khong doc duoc anh: {path}")
  return img


# input: anh mau BGR, duong dan file dap an
# output: ket qua cua grade() kem anh da danh dau va ten detector
def run(img_bgr, key_path):
  layout = load_layout()
  key = load_answer_key(key_path)
  template = read_image(TEMPLATE_PATH, cv2.IMREAD_GRAYSCALE)

  gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
  aligned, detector = align(gray, template)
  # preprocess nhan anh BGR nen doi lai thanh 3 kenh
  binary = preprocess(cv2.cvtColor(aligned, cv2.COLOR_GRAY2BGR), "gaussian")
  graded = grade(read_sheet(binary, layout), key)
  return {**graded, "overlay": draw(aligned, layout, graded), "detector": detector}


def main():
  if len(sys.argv) not in (3, 4):
    sys.exit(__doc__)
  output = sys.argv[3] if len(sys.argv) == 4 else "ket_qua.jpg"
  try:
    result = run(read_image(sys.argv[1]), sys.argv[2])
  except (AlignmentError, ValueError, OSError) as e:
    sys.exit(f"Loi: {e}")
  cv2.imencode(".jpg", result["overlay"])[1].tofile(output)
  print(f"Diem: {result['score']:g}/10 (can chinh bang {result['detector']})")
  print(f"Dung {result['correct']}, sai {result['wrong']}, "
        f"trong {result['blank']}, xem lai {result['review']}")
  print(f"Anh ket qua: {output}")


if __name__ == "__main__":
  main()
