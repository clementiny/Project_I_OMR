import cv2
import gradio as gr

from src.align import AlignmentError
from src.config import ANSWER_KEY_DIR
from src.pipeline import run

OUTCOMES = {"correct": "Đúng", "wrong": "Sai", "blank": "Trống", "review": "Cần xem lại"}


def grade_image(img_rgb, key_name):
  if img_rgb is None or key_name is None:
    raise gr.Error("Hãy chọn ảnh phiếu và đáp án trước khi chấm.", print_exception=False)
  try:
    # gradio dung RGB, opencv dung BGR
    result = run(cv2.cvtColor(img_rgb, cv2.COLOR_RGB2BGR), ANSWER_KEY_DIR / key_name)
  except AlignmentError as e:
    print(e)  # ly do chi tiet, xem o terminal
    raise gr.Error("Không căn chỉnh được ảnh. Hãy chụp lại rõ nét, đủ 4 mép giấy và dùng đúng mẫu phiếu.", print_exception=False)
  except ValueError as e:
    raise gr.Error(f"File đáp án không hợp lệ: {e}", print_exception=False)

  summary = (f"## Điểm: {result['score']:g}/10\n"
             f"Đúng {result['correct']} · Sai {result['wrong']} · "
             f"Trống {result['blank']} · Cần xem lại {result['review']}")
  rows = [[q, d["choice"] or "", d["answer"], OUTCOMES[d["outcome"]]]
          for q, d in result["details"].items()]
  return cv2.cvtColor(result["overlay"], cv2.COLOR_BGR2RGB), summary, rows


def build_app():
  keys = sorted(p.name for p in ANSWER_KEY_DIR.glob("*.json"))
  with gr.Blocks(title="Chấm phiếu trắc nghiệm") as app:
    gr.Markdown("# Chấm phiếu trắc nghiệm")
    with gr.Row():
      with gr.Column():
        image = gr.Image(label="Ảnh phiếu", type="numpy", sources=["upload", "clipboard"])
        key = gr.Dropdown(keys, value=keys[0] if keys else None, label="Đáp án")
        button = gr.Button("Chấm", variant="primary")
        summary = gr.Markdown()
      overlay = gr.Image(label="Kết quả", interactive=False)
    table = gr.Dataframe(headers=["Câu", "Đã chọn", "Đáp án", "Kết quả"],
                         label="Chi tiết từng câu", interactive=False)
    button.click(grade_image, [image, key], [overlay, summary, table])
  return app


if __name__ == "__main__":
  build_app().launch()
