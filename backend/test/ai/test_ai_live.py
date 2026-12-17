"""
Живые проверки против LiteLLM/OpenRouter.

Включить явно:
  set RUN_AI_CHECKS=1
  .\\.venv\\Scripts\\python.exe -m pytest test/ai/test_ai_live.py -q -s
"""

import os
from pathlib import Path

import pytest

from configuration import FLAT_FOLDER_PATH, RAW_REPORT_FOLDER_PATH, REPORT_FOLDER_PATH
from tasks.pipline.ai_pipeline import assess_cleaning
from tasks.pipline.eq_image import draw_dirt_boxes

pytestmark = pytest.mark.skipif(
    os.getenv("RUN_AI_CHECKS", "").lower() not in ("1", "true", "yes"),
    reason="Set RUN_AI_CHECKS=1 to run live AI checks",
)


@pytest.fixture
def sample_pair() -> tuple[str, str]:
    clear = Path(FLAT_FOLDER_PATH) / "clear_flat_1.png"
    dirty = Path(RAW_REPORT_FOLDER_PATH) / "dirty_flat_1.png"
    if not clear.is_file() or not dirty.is_file():
        pytest.skip("Sample photos clear_flat_1.png / dirty_flat_1.png not found")
    return str(clear), str(dirty)


def test_live_assess_cleaning_returns_comment_and_saves_image(sample_pair):
    clear, dirty = sample_pair
    assessment = assess_cleaning(clear, dirty)

    assert assessment.comment
    assert "Оценка:" in assessment.comment
    assert isinstance(assessment.boxes, list)

    out_name = draw_dirt_boxes(dirty, assessment.boxes)
    out_path = Path(REPORT_FOLDER_PATH) / out_name
    assert out_path.is_file()
    assert out_path.stat().st_size > 0
