"""Unit-проверки парсинга ответа модели (без сети)."""

import pytest

from tasks.ai_parse import _extract_json, _format_comment, _parse_boxes
from tasks.ai_types import DirtBox


def test_extract_json_from_markdown_fence():
    raw = """```json
{"matched": true, "score": 7, "deficiencies": "пыль", "recommendations": "уборка", "boxes": []}
```"""
    data = _extract_json(raw)
    assert data["matched"] is True
    assert data["score"] == 7


def test_extract_json_from_noisy_text():
    raw = 'Вот результат:\n{"matched": false, "score": 0, "deficiencies": "x", "recommendations": "y", "boxes": []}\nконец'
    data = _extract_json(raw)
    assert data["matched"] is False


def test_parse_boxes_clamps_and_filters_invalid():
    boxes = _parse_boxes(
        [
            {"x": 0.1, "y": 0.2, "w": 0.3, "h": 0.4, "label": "пятно"},
            {"x": 0.9, "y": 0.9, "w": 0.5, "h": 0.5, "label": "обрежется"},
            {"x": 0.1, "y": 0.1, "w": 0, "h": 0.2},
            {"bad": True},
        ]
    )
    assert len(boxes) == 2
    assert boxes[0] == DirtBox(x=0.1, y=0.2, w=0.3, h=0.4, label="пятно")
    assert boxes[1].x == 0.9
    assert pytest.approx(boxes[1].w + boxes[1].x) == 1.0


def test_format_comment_for_mismatch():
    text = _format_comment(
        {
            "matched": False,
            "deficiencies": "",
            "score": 9,
            "recommendations": "",
        }
    )
    assert "Оценка: 0" in text
    assert "несоответствие" in text.lower() or "корректные" in text.lower()


def test_format_comment_for_clean_match():
    text = _format_comment(
        {
            "matched": True,
            "deficiencies": "",
            "score": 9,
            "recommendations": "",
        }
    )
    assert "Оценка: 9" in text
    assert "Недостатки:" in text


def test_extract_json_repairs_truncated_response():
    raw = (
        '{"matched": true, "deficiencies": "пыль на полу", "score": 6, '
        '"recommendations": "протрите пол", "boxes": ['
        '{"x": 0.1, "y": 0.2, "w": 0.3, "h": 0.25, "label": "пыль"}, '
        '{"x": 0.5, "y": 0.5, "w": 0.1, "h": 0.1, "label": "пят'
    )
    data = _extract_json(raw)
    assert data["matched"] is True
    assert data["score"] == 6
    assert data["deficiencies"] == "пыль на полу"
    assert len(data["boxes"]) >= 1
    assert data["boxes"][0]["label"] == "пыль"
