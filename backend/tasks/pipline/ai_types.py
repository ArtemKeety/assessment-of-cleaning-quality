
from pathlib import Path
from typing import TypedDict
from dataclasses import dataclass

type PathLike = str | Path



class BoxPayload(TypedDict, total=False):
    x: float
    y: float
    w: float
    h: float
    label: str


class ModelPayload(TypedDict, total=False):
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
