import cv2
import numpy as np

from src.config import INNER_RATIO, T_BLANK, T_CONFIDENT, T_SECOND_RATIO


# ty le pixel muc trong o tron
# input: anh nhi phan tu preprocess() (muc = 0, giay = 255)
def fill_ratio(binary, x, y, r):
  # mask tron nho hon o that de bo vien in san
  mask = np.zeros(binary.shape, dtype=np.uint8)
  cv2.circle(mask, (x, y), int(INNER_RATIO * r), 255, -1)
  return float(np.mean(binary[mask == 255] == 0))


# input: {"A": 0.1, "B": 0.9, ...}
# output: (trang thai, lua chon); lua chon la None neu trong hoac to nhieu o
def classify(ratios):
  ranked = sorted(ratios, key=ratios.get, reverse=True)
  first, second = ratios[ranked[0]], ratios[ranked[1]]

  if first < T_BLANK:
    return "BLANK", None
  if second >= T_BLANK and second >= T_SECOND_RATIO * first:
    return "MULTIPLE", None
  if first < T_CONFIDENT:
    return "AMBIGUOUS", ranked[0]
  return "VALID", ranked[0]


# input: anh nhi phan da can chinh ve cung size template
# output: {1: {"status": "VALID", "choice": "B", "ratios": {...}}, ...}
def read_sheet(binary, layout):
  width, height = layout["size"]
  if binary.shape != (height, width):
    raise ValueError(f"Anh co size {binary.shape[::-1]}, can {(width, height)}")

  results = {}
  for q in layout["questions"]:
    ratios = {c: fill_ratio(binary, *pos) for c, pos in q["bubbles"].items()}
    status, choice = classify(ratios)
    results[q["id"]] = {"status": status, "choice": choice, "ratios": ratios}
  return results
