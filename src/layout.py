import json

from src.config import CHOICES, LAYOUT_PATH, N_QUESTIONS


def load_json(path):
  with open(path, encoding="utf-8") as f:
    return json.load(f)


# output: {"size": [w, h], "questions": [{"id": 1, "bubbles": {"A": [x, y, r], ...}}, ...]}
def load_layout(path=LAYOUT_PATH):
  layout = load_json(path)
  ids = [q["id"] for q in layout["questions"]]
  if ids != list(range(1, N_QUESTIONS + 1)):
    raise ValueError(f"{path}: can du cau 1-{N_QUESTIONS} theo thu tu")
  for q in layout["questions"]:
    if list(q["bubbles"]) != list(CHOICES):
      raise ValueError(f"{path}: cau {q['id']} khong du o {CHOICES}")
  return layout


# output: {1: "A", 2: "C", ...}
def load_answer_key(path):
  key = {int(q): choice for q, choice in load_json(path).items()}
  if sorted(key) != list(range(1, N_QUESTIONS + 1)):
    raise ValueError(f"{path}: can du dap an cau 1-{N_QUESTIONS}")
  for q, choice in key.items():
    if choice not in list(CHOICES):
      raise ValueError(f"{path}: cau {q} co dap an khong hop le: {choice}")
  return key
