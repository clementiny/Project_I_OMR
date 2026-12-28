"""Chay tu thu muc goc cua project:  python -m unittest tests.test_grade -v"""
import unittest

import cv2
import numpy as np

from src.bubbles import classify, fill_ratio, read_sheet
from src.config import CHOICES, N_QUESTIONS
from src.grade import grade
from src.layout import load_layout
from src.visualize import GREEN, RED, YELLOW, draw


def make_results(choices):
  # choices: {cau: (status, choice)}, cac cau con lai bo trong
  results = {q: {"status": "BLANK", "choice": None} for q in range(1, N_QUESTIONS + 1)}
  for q, (status, choice) in choices.items():
    results[q] = {"status": status, "choice": choice}
  return results


KEY_ALL_A = {q: "A" for q in range(1, N_QUESTIONS + 1)}


class TestFillRatio(unittest.TestCase):
  def setUp(self):
    self.paper = np.full((100, 100), 255, dtype=np.uint8)

  def test_empty(self):
    self.assertEqual(fill_ratio(self.paper, 50, 50, 16), 0)

  def test_full(self):
    cv2.circle(self.paper, (50, 50), 16, 0, -1)
    self.assertEqual(fill_ratio(self.paper, 50, 50, 16), 1)

  def test_half(self):
    self.paper[:, :50] = 0
    self.assertAlmostEqual(fill_ratio(self.paper, 50, 50, 16), 0.5, delta=0.05)

  def test_printed_border_is_ignored(self):
    cv2.circle(self.paper, (50, 50), 16, 0, 2)
    self.assertEqual(fill_ratio(self.paper, 50, 50, 16), 0)


class TestClassify(unittest.TestCase):
  def check(self, ratios, expected):
    self.assertEqual(classify(dict(zip(CHOICES, ratios))), expected)

  def test_valid(self):
    self.check([0.1, 0.9, 0.2, 0.3], ("VALID", "B"))

  def test_blank(self):
    self.check([0.1, 0.3, 0.2, 0.3], ("BLANK", None))

  def test_multiple(self):
    self.check([0.9, 0.1, 0.8, 0.2], ("MULTIPLE", None))

  def test_ambiguous(self):
    self.check([0.1, 0.2, 0.6, 0.2], ("AMBIGUOUS", "C"))


class TestReadSheet(unittest.TestCase):
  def test_reads_marked_bubbles(self):
    layout = load_layout()
    width, height = layout["size"]
    sheet = np.full((height, width), 255, dtype=np.uint8)
    for q in layout["questions"]:
      if q["id"] != 1:  # cau 1 bo trong
        x, y, r = q["bubbles"][CHOICES[q["id"] % 4]]
        cv2.circle(sheet, (x, y), r, 0, -1)
    results = read_sheet(sheet, layout)
    self.assertEqual(results[1]["status"], "BLANK")
    for q in range(2, N_QUESTIONS + 1):
      self.assertEqual(results[q]["choice"], CHOICES[q % 4])


class TestGrade(unittest.TestCase):
  def test_all_correct(self):
    graded = grade(make_results({q: ("VALID", "A") for q in KEY_ALL_A}), KEY_ALL_A)
    self.assertEqual(graded["score"], 10)

  def test_each_outcome(self):
    graded = grade(make_results({
      1: ("VALID", "A"),
      2: ("VALID", "B"),
      3: ("MULTIPLE", None),
      4: ("AMBIGUOUS", "A"),  # khop dap an nhung to khong ro: khong tinh diem
    }), KEY_ALL_A)
    self.assertEqual([graded["details"][q]["outcome"] for q in range(1, 6)],
                     ["correct", "wrong", "review", "review", "blank"])
    self.assertEqual((graded["correct"], graded["wrong"], graded["review"], graded["blank"]),
                     (1, 1, 2, N_QUESTIONS - 4))
    self.assertEqual(graded["score"], round(10 / N_QUESTIONS, 2))


class TestDraw(unittest.TestCase):
  def test_colors(self):
    layout = load_layout()
    width, height = layout["size"]
    gray = np.full((height, width), 255, dtype=np.uint8)
    graded = grade(make_results({1: ("VALID", "A"), 2: ("VALID", "B")}), KEY_ALL_A)
    img = draw(gray, layout, graded)
    self.assertEqual(img.shape, (height, width, 3))
    self.assertTrue((gray == 255).all())  # khong ve de len anh goc

    def pixel(q, choice, dx=0):
      x, y, r = layout["questions"][q - 1]["bubbles"][choice]
      return tuple(int(v) for v in img[y, x + dx * (r + 4)])

    self.assertEqual(pixel(1, "A", dx=1), GREEN)
    self.assertEqual(pixel(2, "B", dx=1), RED)
    self.assertEqual(pixel(2, "A"), GREEN)     # cham xanh o dap an dung
    x, y, r = layout["questions"][2]["bubbles"]["A"]
    self.assertEqual(tuple(int(v) for v in img[y, x - r - 7]), YELLOW)


if __name__ == "__main__":
  unittest.main()
