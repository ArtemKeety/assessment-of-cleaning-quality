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


def _fallback_from_partial(text: str) -> ModelPayload:
    """
    Запасной разбор, если json.loads так и не смог.

    Достаёт поля matched/score/deficiencies/recommendations и целые боксы
    регулярками из куска текста — лучше частичный результат, чем падение.
    """
    matched: bool = True
    m_matched = re.search(r'"matched"\s*:\s*(true|false)', text, flags=re.I)
    if m_matched:
        matched = m_matched.group(1).lower() == "true"

    def _str_field(name: str) -> str:
        found = re.search(rf'"{name}"\s*:\s*"((?:\\.|[^"\\])*)"', text)
        return found.group(1) if found else ""

    score: int = 0
    m_score = re.search(r'"score"\s*:\s*(-?\d+)', text)
    if m_score:
        score = int(m_score.group(1))

    box_objs: list[tuple[str, str, str, str, str]] = re.findall(
        r'\{\s*"x"\s*:\s*([0-9.]+)\s*,\s*"y"\s*:\s*([0-9.]+)\s*,\s*"w"\s*:\s*([0-9.]+)\s*,\s*"h"\s*:\s*([0-9.]+)'
        r'(?:\s*,\s*"label"\s*:\s*"((?:\\.|[^"\\])*)")?\s*\}',
        text,
    )
    boxes: list[BoxPayload] = [
        {
            "x": float(x),
            "y": float(y),
            "w": float(w),
            "h": float(h),
            "label": label or "",
        }
        for x, y, w, h, label in box_objs
    ]

    return {
        "matched": matched,
        "deficiencies": _str_field("deficiencies"),
        "score": score,
        "recommendations": _str_field("recommendations"),
        "boxes": boxes,
    }


def _extract_json(text: str) -> ModelPayload:
    """
    Достаёт словарь ModelPayload из сырого ответа модели.

    Порядок попыток:
    1) обычный json.loads;
    2) loads после _repair_truncated_json;
    3) то же для куска до последней };
    4) если всё упало — _fallback_from_partial.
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

    for candidate in candidates:
        try:
            data: Any = json.loads(candidate)
            if isinstance(data, dict):
                return data  # type: ignore[return-value]
        except json.JSONDecodeError:
            continue

    LOGGER.warning("JSON parse failed, using partial fallback. Raw tail: %s", text[-500:])
    return _fallback_from_partial(text)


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
        try:
            x: float = _clamp01(item.get("x", 0))
            y: float = _clamp01(item.get("y", 0))
            w: float = _clamp01(item.get("w", 0))
            h: float = _clamp01(item.get("h", 0))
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
    """Собирает человекочитаемую строку: Недостатки / Оценка / Рекомендации."""
    matched: bool = bool(data.get("matched", True))
    deficiencies: str = str(data.get("deficiencies") or "").strip()
    recommendations: str = str(data.get("recommendations") or "").strip()
    try:
        score: int = int(data.get("score", 0))
    except (TypeError, ValueError):
        score = 0
    score = max(0, min(10, score))

    if not matched:
        deficiencies = deficiencies or "невозможно оценить — несоответствие изображений"
        recommendations = recommendations or "загрузите корректные фото"
        score = 0

    if not deficiencies:
        deficiencies = "не обнаружено" if matched else "невозможно оценить — несоответствие изображений"
    if not recommendations:
        recommendations = "поддерживайте текущий уровень чистоты" if score >= 8 else "уберите заметные загрязнения"

    return (
        f"Недостатки: {deficiencies}. "
        f"Оценка: {score}. "
        f"Рекомендации: {recommendations}."
    )
