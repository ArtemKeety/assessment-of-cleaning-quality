"""Типы и модели данных для AI-оценки чистоты."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import TypedDict

type PathLike = str | Path



class BoxPayload(TypedDict, total=False):
    """Один бокс из ответа модели (координаты 0..1)."""

    x: float
    y: float
    w: float
    h: float
    label: str


class ModelPayload(TypedDict, total=False):
    """Структура JSON, которую ждём от модели."""

    matched: bool
    deficiencies: str
    score: int
    recommendations: str
    boxes: list[BoxPayload]


@dataclass(slots=True, frozen=True)
class DirtBox:
    x: float
    y: float
    w: float
    h: float
    label: str = ""


@dataclass(slots=True, frozen=True)
class CleaningAssessment:
    comment: str
    boxes: list[DirtBox]
