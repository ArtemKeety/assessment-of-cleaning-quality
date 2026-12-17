"""Разбор ответа модели: JSON → ModelPayload, боксы, текст комментария."""

from __future__ import annotations


import orjson as json
from typing import Any
from .ai_types import BoxPayload, DirtBox, ModelPayload


_REQUIRED = frozenset({"matched", "score", "deficiencies", "recommendations", "boxes"})


def parse_json(raw: str) -> ModelPayload:
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON: {raw!r}") from exc


def check_missing(data: ModelPayload) -> ModelPayload:
    missing = [key for key in _REQUIRED if key not in data]
    if missing:
        raise ValueError(f"Model JSON missing required fields: {missing}")
    return data


def parse_boxes(raw_boxes: list[BoxPayload] | list[dict[str, Any]]) -> list[DirtBox]:
    try:
        boxes: list[DirtBox] = [
            DirtBox(x=item["x"], y=item["y"], w=item["w"], h=item["h"], label=str(item.get("label", "")).strip())
            for item in raw_boxes[:8]
        ]
        return boxes
    except KeyError as exc:
        raise ValueError(f"Invalid JSON box: {raw_boxes!r}") from exc



def format_comment(data: ModelPayload | dict[str, Any]) -> str:
    matched = bool(data["matched"])
    deficiencies = str(data.get("deficiencies", "")).strip()
    recommendations = str(data.get("recommendations",  "")).strip()
    score = data["score"]
    try:
        score = int(score)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Invalid score: {data.get('score')!r}") from exc

    score = 0 if not matched else max(0, min(10, score))
    return (
        f"Недостатки: {deficiencies}. "
        f"Оценка: {score}. "
        f"Рекомендации: {recommendations}."
    )
