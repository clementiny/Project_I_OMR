import cv2

from src.config import N_QUESTIONS

# opencv dung thu tu mau BGR, khong phai RGB
GREEN = (0, 170, 0)
RED = (0, 0, 255)
YELLOW = (0, 190, 255)


# input: anh xam da can chinh ve cung size template, layout, ket qua tu grade()
# output: anh mau BGR da danh dau, anh goc giu nguyen
def draw(aligned_gray, layout, graded):
  # anh xam chi co 1 kenh, doi sang 3 kenh moi ve mau duoc
  img = cv2.cvtColor(aligned_gray, cv2.COLOR_GRAY2BGR)

  for q in layout["questions"]:
    bubbles, detail = q["bubbles"], graded["details"][q["id"]]
    outcome = detail["outcome"]

    if outcome == "correct":
      x, y, r = bubbles[detail["choice"]]
      cv2.circle(img, (x, y), r + 4, GREEN, 4)

    elif outcome == "wrong":
      x, y, r = bubbles[detail["choice"]]
      cv2.circle(img, (x, y), r + 4, RED, 4)
      x, y, r = bubbles[detail["answer"]]
      cv2.circle(img, (x, y), r // 2, GREEN, -1)  # -1: to dac

    else:  # blank, review: khung vang quanh ca hang
      xa, y, r = bubbles["A"]
      xd = bubbles["D"][0]
      pad = r + 7
      cv2.rectangle(img, (xa - pad, y - pad), (xd + pad, y + pad), YELLOW, 3)

  # viet khong dau vi font cua putText thieu cac chu nhu ể, ố, ạ (se hien dau ?)
  text = (f"Diem: {graded['score']:g}/10   Dung: {graded['correct']}/{N_QUESTIONS}   "
          f"Sai: {graded['wrong']}   Trong: {graded['blank']}   Xem lai: {graded['review']}")
  cv2.putText(img, text, (60, 55), cv2.FONT_HERSHEY_SIMPLEX, 1.2, RED, 3, cv2.LINE_AA)
  return img
