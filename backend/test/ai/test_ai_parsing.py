"""Unit-проверки парсинга ответа модели (без сети)."""

import pytest

from tasks.pipline.ai_parse import check_missing, format_comment, parse_boxes, parse_json
from tasks.pipline.ai_types import DirtBox


_OK = {
    "matched": True,
    "score": 7,
    "deficiencies": "пыль",
    "recommendations": "уборка",
    "boxes": [],
}


def test_parse_json_ok():
    data = parse_json(
        '{"matched": true, "score": 7, "deficiencies": "пыль", '
        '"recommendations": "уборка", "boxes": []}'
    )
    assert data["matched"] is True
    assert data["score"] == 7


def test_parse_json_invalid_raises():
    with pytest.raises(ValueError, match="Invalid JSON"):
        parse_json("not-json")


def test_check_missing_ok():
    assert check_missing(dict(_OK)) == _OK


def test_check_missing_rejects_absent_fields():
    with pytest.raises(ValueError, match="missing required fields"):
        check_missing({"matched": True, "score": 5})


def test_parse_boxes_reads_label_and_limits_to_eight():
    raw = [
        {"x": 0.1, "y": 0.2, "w": 0.3, "h": 0.4, "label": "пятно"},
        {"x": 0.5, "y": 0.5, "w": 0.1, "h": 0.1},
        *[{"x": 0.0, "y": 0.0, "w": 0.05, "h": 0.05, "label": str(i)} for i in range(10)],
    ]
    boxes = parse_boxes(raw)
    assert len(boxes) == 8
    assert boxes[0] == DirtBox(x=0.1, y=0.2, w=0.3, h=0.4, label="пятно")
    assert boxes[1].label == ""


def test_parse_boxes_rejects_incomplete_item():
    with pytest.raises(ValueError, match="Invalid JSON box"):
        parse_boxes([{"x": 0.1, "y": 0.2}])


def test_format_comment_for_mismatch_forces_score_zero():
    text = format_comment(
        {
            "matched": False,
            "deficiencies": "несоответствие ракурса",
            "score": 9,
            "recommendations": "загрузите корректные фото",
        }
    )
    assert "Оценка: 0" in text
    assert "несоответствие ракурса" in text
    assert "загрузите корректные фото" in text


def test_format_comment_for_clean_match():
    text = format_comment(
        {
            "matched": True,
            "deficiencies": "не обнаружено",
            "score": 9,
            "recommendations": "поддерживайте текущий уровень чистоты",
        }
    )
    assert "Оценка: 9" in text
    assert "Недостатки: не обнаружено" in text
    assert "поддерживайте текущий уровень чистоты" in text


def test_format_comment_rejects_bad_score():
    with pytest.raises(ValueError, match="Invalid score"):
        format_comment(
            {
                "matched": True,
                "score": "bad",
                "deficiencies": "x",
                "recommendations": "y",
            }
        )


def test_format_comment_clamps_score():
    text = format_comment(
        {
            "matched": True,
            "score": 99,
            "deficiencies": "x",
            "recommendations": "y",
        }
    )
    assert "Оценка: 10" in text
