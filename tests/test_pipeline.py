"""Chay tu thu muc goc cua project:  python -m unittest tests.test_pipeline -v"""
import unittest

import cv2
import numpy as np

from scripts.make_sample import fake_photo, sample_marks
from src.align import AlignmentError, check_homography, img_align
from src.config import ANSWER_KEY_DIR, TEMPLATE_PATH
from src.layout import load_answer_key
from src.pipeline import run

KEY_PATH = ANSWER_KEY_DIR / "de_01.json"


class TestPipeline(unittest.TestCase):
  def test_fake_photo(self):
    result = run(fake_photo(sample_marks(load_answer_key(KEY_PATH))), KEY_PATH)
    counts = [result[k] for k in ("correct", "wrong", "blank", "review")]
    self.assertEqual(counts, [36, 2, 1, 1])
    self.assertEqual(result["score"], 9)
    self.assertEqual(result["details"][3]["outcome"], "wrong")
    self.assertEqual(result["details"][7]["status"], "MULTIPLE")

  def test_orb_keeps_sheet_in_place(self):
    template = cv2.imread(str(TEMPLATE_PATH), cv2.IMREAD_GRAYSCALE)
    aligned = img_align(template, template, "orb", show=False)
    self.assertLess(np.abs(aligned.astype(int) - template).mean(), 1)


class TestRejectBadPhoto(unittest.TestCase):
  def check_rejected(self, img):
    with self.assertRaises(AlignmentError):
      run(img, KEY_PATH)

  def test_blank_image(self):
    self.check_rejected(np.full((1400, 1000, 3), 255, dtype=np.uint8))

  def test_noise(self):
    noise = np.random.default_rng(0).integers(0, 256, (700, 500, 3), dtype=np.uint8)
    self.check_rejected(noise)

  def test_mirrored_sheet(self):
    self.check_rejected(cv2.flip(cv2.imread(str(TEMPLATE_PATH)), 1))


class TestCheckHomography(unittest.TestCase):
  SHAPE = (200, 100)

  def grid(self, width=100, height=200):
    return np.float32([[x, y] for x in np.linspace(1, width - 1, 6)
                       for y in np.linspace(1, height - 1, 6)])

  def test_accepts_good(self):
    check_homography(np.eye(3), self.grid(), self.SHAPE)

  def test_rejects_few_points(self):
    with self.assertRaises(AlignmentError):
      check_homography(np.eye(3), self.grid()[::6], self.SHAPE)

  def test_rejects_points_in_one_corner(self):
    with self.assertRaises(AlignmentError):
      check_homography(np.eye(3), self.grid(40, 80), self.SHAPE)

  def test_rejects_mirror(self):
    with self.assertRaises(AlignmentError):
      check_homography(np.diag([-1.0, 1, 1]), self.grid(), self.SHAPE)


if __name__ == "__main__":
  unittest.main()
