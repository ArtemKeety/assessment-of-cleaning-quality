"""Пайплайн оценки чистоты: фото → модель → JSON → comment + boxes."""

from __future__ import annotations

from openai import APIConnectionError, APIError, APITimeoutError

from utils import CustomRetry
from .ai_ask import ask_model
from .ai_parse import _format_comment, _parse_boxes, parse_json
from .ai_types import CleaningAssessment


@CustomRetry(
    5,
    1,
    APIError,
    APIConnectionError,
    APITimeoutError,
    ConnectionError,
    ValueError,
    RuntimeError,
)
def assess_cleaning(clear: str, dirty: str) -> CleaningAssessment:
    raw = ask_model(clear, dirty)
    data = parse_json(raw)
    return CleaningAssessment(
        comment=_format_comment(data),
        boxes=_parse_boxes(data.get("boxes")),
    )
