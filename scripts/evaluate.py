"""Danh gia tren anh trong data/test_sets, dua vao labels.csv.

labels.csv co 3 cot:
  filename   ten file, vi du 01.jpg
  condition  ten thu muc con, vi du scan_chuan
  answers    40 ky tu: A/B/C/D la o da to, - la bo trong, M la to nhieu o

Chay tu thu muc goc cua project:  python scripts/evaluate.py
Ket qua: reports/results.csv
"""
import sys
import time
from pathlib import Path

import cv2
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.align import AlignmentError, img_align
from src.bubbles import read_sheet
from src.config import CHOICES, N_QUESTIONS, TEMPLATE_PATH
from src.layout import load_layout
from src.pipeline import read_image
from src.preprocess import preprocess

DATA_DIR = ROOT / "data" / "test_sets"
OUTPUT = ROOT / "reports" / "results.csv"

# cac cach can so sanh: (detector, cach nhi phan)
METHODS = [("sift", "adaptive"), ("orb", "adaptive"), ("sift", "otsu")]


def binarize(aligned, method):
  if method == "adaptive":
    return preprocess(cv2.cvtColor(aligned, cv2.COLOR_GRAY2BGR), "gaussian")
  # otsu: tu tim 1 nguong chung cho ca anh
  blurred = cv2.GaussianBlur(aligned, (15, 15), 0)
  return cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]


# doi ket qua doc thanh chuoi cung quy uoc voi labels.csv, ? la AMBIGUOUS
def to_string(results):
  symbols = {"BLANK": "-", "MULTIPLE": "M", "AMBIGUOUS": "?"}
  return "".join(symbols.get(r["status"], r["choice"]) for r in results.values())


def load_labels(data_dir):
  labels = pd.read_csv(data_dir / "labels.csv", dtype=str, keep_default_na=False)
  for row in labels.itertuples():
    if len(row.answers) != N_QUESTIONS or set(row.answers) - set(CHOICES + "-M"):
      raise ValueError(f"labels.csv, {row.condition}/{row.filename}: "
                       f"answers phai co {N_QUESTIONS} ky tu A/B/C/D/-/M")
  return labels


def evaluate(data_dir):
  labels, layout = load_labels(data_dir), load_layout()
  template = read_image(TEMPLATE_PATH, cv2.IMREAD_GRAYSCALE)
  records = []
  for row in labels.itertuples():
    # doc anh mau roi doi sang xam, giong pipeline
    img = read_image(data_dir / row.condition / row.filename)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    aligned = {}
    for detector in dict.fromkeys(d for d, _ in METHODS):
      start = time.perf_counter()
      try:
        warped = img_align(gray, template, detector, show=False)
      except AlignmentError:
        warped = None
      aligned[detector] = (warped, time.perf_counter() - start)

    for detector, threshold in METHODS:
      warped, seconds = aligned[detector]
      predicted = None
      if warped is not None:
        predicted = to_string(read_sheet(binarize(warped, threshold), layout))
      records.append({"condition": row.condition, "detector": detector, "threshold": threshold,
                      "truth": row.answers, "predicted": predicted, "seconds": seconds})
  return pd.DataFrame(records)


# precision: trong cac cau may bao to nhieu o, bao nhieu cau dung la vay
# recall: trong cac cau that su to nhieu o, may tim ra bao nhieu
def summarize(group):
  done = group[group["predicted"].notna()]  # chi anh can chinh duoc
  pairs = [(t, p) for truth, predicted in zip(done["truth"], done["predicted"])
           for t, p in zip(truth, predicted)]
  hit = sum(t == p == "M" for t, p in pairs)
  said = sum(p == "M" for _, p in pairs)
  real = sum(t == "M" for t, _ in pairs)
  # doc nham sang o khac: loi nguy hiem nhat vi khong duoc bao xem lai
  misread = sum(p in CHOICES and p != t for t, p in pairs)
  return pd.Series({
    "images": len(group),
    "align_rate": len(done) / len(group),
    "question_acc": sum(t == p for t, p in pairs) / len(pairs) if pairs else None,
    "sheet_acc": (done["truth"] == done["predicted"]).mean() if pairs else None,
    "misread": misread,
    "multiple_precision": hit / said if said else None,
    "multiple_recall": hit / real if real else None,
    "align_seconds": group["seconds"].mean(),
  })


def make_report(records):
  keys = ["detector", "threshold"]
  columns = [c for c in records.columns if c not in keys + ["condition"]]
  by_condition = records.groupby(["condition"] + keys, sort=False)[columns].apply(summarize)
  total = records.groupby(keys, sort=False)[columns].apply(summarize)
  total = pd.concat({"TAT_CA": total}, names=["condition"])
  return pd.concat([by_condition, total]).round(3).reset_index()


def main():
  if (DATA_DIR / "labels.csv").stat().st_size == 0 or load_labels(DATA_DIR).empty:
    sys.exit("labels.csv chua co anh nao, xem huong dan o dau file scripts/evaluate.py")
  report = make_report(evaluate(DATA_DIR))
  OUTPUT.parent.mkdir(exist_ok=True)
  report.to_csv(OUTPUT, index=False)
  print(report.to_string(index=False))
  print(f"Da ghi {OUTPUT}")


if __name__ == "__main__":
  main()
