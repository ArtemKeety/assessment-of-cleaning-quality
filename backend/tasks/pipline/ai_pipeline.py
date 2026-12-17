"""Пайплайн оценки чистоты: фото → модель → JSON → comment + boxes."""

from __future__ import annotations

from utils import CustomRetry
from .ai_ask import ask_model
from .ai_types import CleaningAssessment, PathLike
from .ai_parse import format_comment, parse_boxes, parse_json, check_missing



@CustomRetry(3, 1, ValueError)
def assess_cleaning(clear: PathLike, dirty: PathLike) -> CleaningAssessment:
    raw = ask_model(clear, dirty)
    data = parse_json(raw)
    data = check_missing(data)
    comments = format_comment(data)
    boxes = parse_boxes(data["boxes"])
    return CleaningAssessment(comment=comments, boxes=boxes)
