"""Tao 1 anh phieu GIA (khong phai anh chup that) de thu chuong trinh khi chua co anh.

Chay tu thu muc goc cua project:  python scripts/make_sample.py
Ket qua: data/samples/phieu_gia.jpg, cham voi answer_keys/de_01.json
"""
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.config import ANSWER_KEY_DIR, TEMPLATE_PATH
from src.layout import load_answer_key, load_layout

OUTPUT = ROOT / "data" / "samples" / "phieu_gia.jpg"


# marks: {cau: "B"} to 1 o, {cau: "BD"} to 2 o, {cau: ""} bo trong
def fake_photo(marks, angle=6):
  sheet = cv2.imread(str(TEMPLATE_PATH), cv2.IMREAD_GRAYSCALE)
  for q in load_layout()["questions"]:
    for choice in marks[q["id"]]:
      x, y, r = q["bubbles"][choice]
      cv2.circle(sheet, (x, y), r - 1, 60, -1)

  # gia lap khi chup: thu nho, xoay, nen toi, sang khong deu, nhieu
  h, w = sheet.shape
  M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 0.85)
  photo = cv2.warpAffine(sheet, M, (w, h), borderValue=120)
  photo = photo * np.linspace(1, 0.7, w) + np.random.default_rng(0).normal(0, 3, (h, w))
  photo = np.clip(photo, 0, 255).astype(np.uint8)
  return cv2.cvtColor(photo, cv2.COLOR_GRAY2BGR)


def sample_marks(key):
  marks = dict(key)
  marks[3] = "A" if key[3] != "A" else "B"    # sai
  marks[19] = "A" if key[19] != "A" else "B"  # sai
  marks[5] = ""                               # trong
  marks[7] = "BD"                             # to 2 o
  return marks


if __name__ == "__main__":
  key = load_answer_key(ANSWER_KEY_DIR / "de_01.json")
  OUTPUT.parent.mkdir(parents=True, exist_ok=True)
  cv2.imwrite(str(OUTPUT), fake_photo(sample_marks(key)))
  print(f"Da tao {OUTPUT}: 36 dung, 2 sai, 1 trong, 1 xem lai")
