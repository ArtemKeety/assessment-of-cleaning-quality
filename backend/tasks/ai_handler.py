"""
Ручной запуск AI-оценки чистоты.

Запуск:
  python -m tasks.ai_handler
  python tasks/ai_handler.py
"""

from __future__ import annotations

import os
import sys

# Чтобы работал и `python tasks/ai_handler.py`
_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)


def sample_pairs() -> list[tuple[str, str]]:
    """Тестовые пары clear_flat_N / dirty_flat_N из static/."""
    root: str = os.path.join(_ROOT, "static")
    flat_dir: str = os.path.join(root, "flat")
    raw_dir: str = os.path.join(root, "raw_report")
    return [
        (
            os.path.join(flat_dir, f"clear_flat_{i}.png"),
            os.path.join(raw_dir, f"dirty_flat_{i}.png"),
        )
        for i in (1, 2, 3)
    ]


def main() -> None:
    """Локальный прогон: оценка → сохранить картинку → показать."""
    from PIL import Image

    from configuration import AI_API_BASE, AI_MODEL, REPORT_FILE_PATH
    from tasks.ai_pipeline import assess_cleaning
    from tasks.ai_types import CleaningAssessment
    from tasks.eq_image import draw_dirt_boxes

    os.makedirs(REPORT_FILE_PATH, exist_ok=True)
    print(f"Using {AI_MODEL} @ {AI_API_BASE}")

    for clear_path, dirty_path in sample_pairs():
        result: CleaningAssessment = assess_cleaning(clear_path, dirty_path)
        image_name: str = draw_dirt_boxes(dirty_path, result.boxes)
        out_path: str = os.path.join(REPORT_FILE_PATH, image_name)

        print(result.comment)
        print(f"boxes ({len(result.boxes)}): {result.boxes}")
        print(f"saved: {out_path}")
        try:
            Image.open(out_path).show()
        except OSError as exc:
            print(f"cannot open preview: {exc}")
        print("---")


if __name__ == "__main__":
    main()
