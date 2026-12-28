from src.config import N_QUESTIONS


# ket luan cho 1 cau: correct / wrong / blank / review (can nguoi xem lai)
def judge(status, choice, answer):
  if status == "BLANK":
    return "blank"
  if status != "VALID":  # MULTIPLE, AMBIGUOUS
    return "review"
  return "correct" if choice == answer else "wrong"


# input: results tu read_sheet(), key tu load_answer_key()
# output: diem thang 10, so cau moi loai, chi tiet tung cau
def grade(results, key):
  counts = {"correct": 0, "wrong": 0, "blank": 0, "review": 0}
  details = {}
  for q, answer in key.items():
    status, choice = results[q]["status"], results[q]["choice"]
    outcome = judge(status, choice, answer)
    counts[outcome] += 1
    details[q] = {"status": status, "choice": choice, "answer": answer, "outcome": outcome}

  score = round(10 * counts["correct"] / N_QUESTIONS, 2)
  return {"score": score, **counts, "details": details}
