"""Разбор ответа модели: JSON → ModelPayload, боксы, текст комментария."""

from __future__ import annotations


import re
import orjson as json
from typing import Any

from .ai_types import BoxPayload, DirtBox, ModelPayload

_REQUIRED = ("matched", "score", "deficiencies", "recommendations", "boxes")


def parse_json(raw: str) -> ModelPayload:
    return _extract_json(raw)


def _clamp01(value: float | int | str) -> float:
    return max(0.0, min(1.0, float(value)))


def _strip_code_fence(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    return text.strip()


def _repair_truncated_json(blob: str) -> str:
    """Чинит обрезанный JSON (незакрытые кавычки / скобки)."""
    s = blob.strip()
    s = re.sub(r",\s*(\"[^\"]*\"?\s*:?)?\s*$", "", s)
    s = re.sub(r",\s*$", "", s)
    if s.count('"') % 2 == 1:
        s += '"'
    open_curly = s.count("{") - s.count("}")
    open_square = s.count("[") - s.count("]")
    if open_square < 0 or open_curly < 0:
        return s
    return s + "]" * open_square + "}" * open_curly


def _require_payload(data: dict[str, Any]) -> ModelPayload:
    missing = [key for key in _REQUIRED if key not in data]
    if missing:
        raise ValueError(f"Model JSON missing required fields: {missing}")
    return data  # type: ignore[return-value]


def _extract_json(text: str) -> ModelPayload:
    text = _strip_code_fence(text)
    start = text.find("{")
    if start < 0:
        raise ValueError("Model response is not JSON")
    blob = text[start:]

    candidates = [blob, _repair_truncated_json(blob)]
    last_brace = blob.rfind("}")
    if last_brace > 0:
        cut = blob[: last_brace + 1]
        candidates.extend((cut, _repair_truncated_json(cut)))

    for candidate in candidates:
        try:
            data = json.loads(candidate)
        except json.JSONDecodeError:
            continue
        if isinstance(data, dict):
            return _require_payload(data)

    raise ValueError("Failed to parse model JSON")


def _parse_boxes(raw_boxes: list[BoxPayload] | list[dict[str, Any]] | None) -> list[DirtBox]:
    if not isinstance(raw_boxes, list):
        return []

    boxes: list[DirtBox] = []
    for item in raw_boxes[:8]:
        if not isinstance(item, dict) or not all(k in item for k in ("x", "y", "w", "h")):
            continue
        try:
            x = _clamp01(item["x"])
            y = _clamp01(item["y"])
            w = _clamp01(item["w"])
            h = _clamp01(item["h"])
        except (TypeError, ValueError):
            continue

        if w <= 0 or h <= 0:
            continue
        w = min(w, 1 - x)
        h = min(h, 1 - y)
        if w <= 0 or h <= 0:
            continue

        boxes.append(
            DirtBox(
                x=x,
                y=y,
                w=w,
                h=h,
                label=str(item.get("label") or "").strip(),
            )
        )
    return boxes


def _format_comment(data: ModelPayload | dict[str, Any]) -> str:
    if "matched" not in data or "score" not in data:
        raise ValueError("Model JSON missing matched/score")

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
