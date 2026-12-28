from pathlib import Path

# duong dan (tinh tu thu muc goc, chay o dau cung dung)
ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_PATH = ROOT / "templates" / "template.png"
LAYOUT_PATH = ROOT / "templates" / "layout.json"
ANSWER_KEY_DIR = ROOT / "answer_keys"

# phieu
N_QUESTIONS = 40
CHOICES = "ABCD"

# doc o: fill_ratio = ty le muc trong o, tu 0 den 1
# gia tri khoi dau tu anh gia, can chinh lai theo anh chup that
INNER_RATIO = 0.7      # chi xet 70% ban kinh de bo vien in san
T_BLANK = 0.5          # duoi muc nay: o trong (chu A/B/C/D in san da chiem ~0.3)
T_CONFIDENT = 0.65     # tu muc nay: chac chan la da to
T_SECOND_RATIO = 0.6   # o thu hai dam >= 60% o dam nhat: to nhieu o
