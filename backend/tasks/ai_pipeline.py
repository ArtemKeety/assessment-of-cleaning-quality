"""Пайплайн оценки чистоты: фото → модель → JSON → comment + boxes."""

from __future__ import annotations

from openai import APIConnectionError, APIError, APITimeoutError

from customlogger import LOGGER
from utils import CustomRetry
from .ai_ask import ask_model
from .ai_parse import _format_comment, _parse_boxes, parse_json
from .ai_types import CleaningAssessment, DirtBox, ModelPayload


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
    """
    Один пайплайн:
      clear/dirty → модель → JSON → comment + boxes
    """
    raw: str = ask_model(clear, dirty)
    data: ModelPayload = parse_json(raw)
    boxes: list[DirtBox] = _parse_boxes(data.get("boxes"))
    comment: str = _format_comment(data)

    LOGGER.info("AI boxes=%s comment=%s", len(boxes), comment)
    return CleaningAssessment(comment=comment, boxes=boxes)
