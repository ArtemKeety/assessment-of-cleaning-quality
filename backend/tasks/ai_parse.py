"""Разбор ответа модели: JSON → ModelPayload, боксы, текст комментария."""

from __future__ import annotations

import json
import re
from typing import Any

from customlogger import LOGGER
from .ai_types import BoxPayload, DirtBox, ModelPayload


def parse_json(raw: str) -> ModelPayload:
    """Разбирает ответ модели в словарь ModelPayload (с логированием ошибки)."""
    try:
        return _extract_json(raw)
    except Exception:
        LOGGER.error("Failed to parse model JSON. Raw response:\n%s", raw[:3000])
        raise


def _clamp01(value: float | int | str) -> float:
    """Зажимает число в диапазон [0, 1]."""
    return max(0.0, min(1.0, float(value)))


def _strip_code_fence(text: str) -> str:
    """Убирает markdown-обёртку ```json ... ```, если модель её добавила."""
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    return text.strip()


def _repair_truncated_json(blob: str) -> str:
    """
    Чинит обрезанный JSON, когда модель упёрлась в max_tokens.

    Что делает:
    - срезает хвост после последней запятой (недописанный ключ/значение);
    - закрывает незакрытую строку кавычкой;
    - дописывает недостающие ] и }, чтобы объект стал валидным.
    """
    s: str = blob.strip()
    s = re.sub(r",\s*(\"[^\"]*\"?\s*:?)?\s*$", "", s)
    s = re.sub(r",\s*$", "", s)

    if s.count('"') % 2 == 1:
        s += '"'

    open_curly: int = s.count("{") - s.count("}")
    open_square: int = s.count("[") - s.count("]")
    if open_square < 0 or open_curly < 0:
        return s

    s += "]" * open_square
    s += "}" * open_curly
    return s


def _require_payload(data: dict[str, Any]) -> ModelPayload:
    """Проверяет обязательные поля модели; без подстановок дефолтов."""
    missing = [key for key in ("matched", "score", "deficiencies", "recommendations", "boxes") if key not in data]
    if missing:
        raise ValueError(f"Model JSON missing required fields: {missing}; got keys={sorted(data)}")
    return data  # type: ignore[return-value]


def _extract_json(text: str) -> ModelPayload:
    """
    Достаёт словарь ModelPayload из сырого ответа модели.

    Порядок попыток:
    1) обычный json.loads;
    2) loads после _repair_truncated_json;
    3) то же для куска до последней }.
    Без regex-fallback и без выдуманных значений.
    """
    text = _strip_code_fence(text)
    start: int = text.find("{")
    if start < 0:
        raise ValueError(f"Model response is not JSON: {text[:300]}")
    blob: str = text[start:]

    candidates: list[str] = [blob, _repair_truncated_json(blob)]
    last_brace: int = blob.rfind("}")
    if last_brace > 0:
        candidates.append(blob[: last_brace + 1])
        candidates.append(_repair_truncated_json(blob[: last_brace + 1]))

    last_error: Exception | None = None
    for candidate in candidates:
        try:
            data: Any = json.loads(candidate)
            if isinstance(data, dict):
                return _require_payload(data)
        except (json.JSONDecodeError, ValueError) as exc:
            last_error = exc
            continue

    raise ValueError(f"Failed to parse model JSON: {last_error}; tail={text[-500:]}")


def _parse_boxes(raw_boxes: list[BoxPayload] | list[dict[str, Any]] | None) -> list[DirtBox]:
    """
    Превращает сырые боксы из JSON в DirtBox.

    Отбрасывает битые/нулевые, зажимает координаты в 0..1, максимум 8 штук.
    """
    if not isinstance(raw_boxes, list):
        return []

    boxes: list[DirtBox] = []
    for item in raw_boxes[:8]:
        if not isinstance(item, dict):
            continue
        if not all(key in item for key in ("x", "y", "w", "h")):
            continue
        try:
            x: float = _clamp01(item["x"])
            y: float = _clamp01(item["y"])
            w: float = _clamp01(item["w"])
            h: float = _clamp01(item["h"])
        except (TypeError, ValueError):
            continue

        if w <= 0 or h <= 0:
            continue
        if x + w > 1:
            w = 1 - x
        if y + h > 1:
            h = 1 - y
        if w <= 0 or h <= 0:
            continue

        label: str = str(item.get("label") or "").strip()
        boxes.append(DirtBox(x=x, y=y, w=w, h=h, label=label))
    return boxes


def _format_comment(data: ModelPayload | dict[str, Any]) -> str:
    """Собирает человекочитаемую строку из полей модели без подстановки текстов."""
    if "matched" not in data or "score" not in data:
        raise ValueError(f"Model JSON missing matched/score: keys={sorted(data)}")

    matched: bool = bool(data["matched"])
    deficiencies: str = str(data.get("deficiencies") or "").strip()
    recommendations: str = str(data.get("recommendations") or "").strip()
    try:
        score: int = int(data["score"])
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Invalid score from model: {data.get('score')!r}") from exc
    score = max(0, min(10, score))
    if not matched:
        score = 0

    return (
        f"Недостатки: {deficiencies}. "
        f"Оценка: {score}. "
        f"Рекомендации: {recommendations}."
    )
