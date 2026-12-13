import json
import os
import re
from dataclasses import dataclass

from openai import APIConnectionError, APIError, APITimeoutError, OpenAI

from configuration import (
    AI_API_BASE,
    AI_API_KEY,
    AI_MAX_TOKENS,
    AI_MODEL,
    AI_TEMPERATURE,
    AI_TOP_P,
)
from customlogger import LOGGER
from utils import CustomRetry, encoding_file

client = OpenAI(
    base_url=AI_API_BASE,
    api_key=AI_API_KEY,
)

PROMPT = """
Ты ассистент оценки чистоты квартир. Даны 2 фото: 1) чистое эталонное, 2) оцениваемое.
Ответь ТОЛЬКО компактным JSON без markdown и без текста вокруг:

{"matched":true,"deficiencies":"...","score":0,"recommendations":"...","boxes":[{"x":0.1,"y":0.2,"w":0.3,"h":0.2,"label":"пятно"}]}

Правила:
- x,y,w,h в диапазоне 0..1 относительно второго фото (левый верх + ширина/высота)
- boxes: максимум 8 зон грязи/мусора/пятен; если чисто — []
- matched=false и score=0, если сцены не про одну и ту же комнату/ракурс
- deficiencies и recommendations — короткие строки на русском
- score целое 0..10
"""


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


def choice_type(path: str) -> str:
    match os.path.basename(path).split(".")[-1].lower():
        case "jpg" | "jpeg":
            return "image/jpeg"
        case "png":
            return "image/png"
        case _:
            return "image/jpeg"


def _clamp01(value: float) -> float:
    return max(0.0, min(1.0, float(value)))


def _strip_code_fence(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    return text.strip()


def _repair_truncated_json(blob: str) -> str:
    """Best-effort close for JSON cut off by max_tokens."""
    s = blob.strip()
    # drop trailing incomplete key/value fragment after last safe boundary
    s = re.sub(r",\s*(\"[^\"]*\"?\s*:?)?\s*$", "", s)
    s = re.sub(r",\s*$", "", s)

    # if odd number of unescaped quotes, close the open string
    if s.count('"') % 2 == 1:
        s += '"'

    open_curly = s.count("{") - s.count("}")
    open_square = s.count("[") - s.count("]")
    if open_square < 0 or open_curly < 0:
        return s

    s += "]" * open_square
    s += "}" * open_curly
    return s


def _fallback_from_partial(text: str) -> dict:
    """Recover fields even if JSON is badly truncated."""
    matched = True
    m = re.search(r'"matched"\s*:\s*(true|false)', text, flags=re.I)
    if m:
        matched = m.group(1).lower() == "true"

    def _str_field(name: str) -> str:
        found = re.search(rf'"{name}"\s*:\s*"((?:\\.|[^"\\])*)"', text)
        return found.group(1) if found else ""

    score = 0
    m_score = re.search(r'"score"\s*:\s*(-?\d+)', text)
    if m_score:
        score = int(m_score.group(1))

    box_objs = re.findall(
        r'\{\s*"x"\s*:\s*([0-9.]+)\s*,\s*"y"\s*:\s*([0-9.]+)\s*,\s*"w"\s*:\s*([0-9.]+)\s*,\s*"h"\s*:\s*([0-9.]+)'
        r'(?:\s*,\s*"label"\s*:\s*"((?:\\.|[^"\\])*)")?\s*\}',
        text,
    )
    boxes = []
    for x, y, w, h, label in box_objs:
        boxes.append(
            {
                "x": float(x),
                "y": float(y),
                "w": float(w),
                "h": float(h),
                "label": label or "",
            }
        )

    return {
        "matched": matched,
        "deficiencies": _str_field("deficiencies"),
        "score": score,
        "recommendations": _str_field("recommendations"),
        "boxes": boxes,
    }


def _extract_json(text: str) -> dict:
    text = _strip_code_fence(text)
    start = text.find("{")
    if start < 0:
        raise ValueError(f"Model response is not JSON: {text[:300]}")
    blob = text[start:]

    candidates = [blob, _repair_truncated_json(blob)]
    # also try cutting to last complete-looking brace and repairing
    last_brace = blob.rfind("}")
    if last_brace > 0:
        candidates.append(blob[: last_brace + 1])
        candidates.append(_repair_truncated_json(blob[: last_brace + 1]))

    for candidate in candidates:
        try:
            data = json.loads(candidate)
            if isinstance(data, dict):
                return data
        except json.JSONDecodeError:
            continue

    LOGGER.warning("JSON parse failed, using partial fallback. Raw tail: %s", text[-500:])
    return _fallback_from_partial(text)


def _parse_boxes(raw_boxes) -> list[DirtBox]:
    if not isinstance(raw_boxes, list):
        return []

    boxes: list[DirtBox] = []
    for item in raw_boxes[:8]:
        if not isinstance(item, dict):
            continue
        try:
            x = _clamp01(item.get("x", 0))
            y = _clamp01(item.get("y", 0))
            w = _clamp01(item.get("w", 0))
            h = _clamp01(item.get("h", 0))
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

        label = str(item.get("label") or "").strip()
        boxes.append(DirtBox(x=x, y=y, w=w, h=h, label=label))
    return boxes


def _format_comment(data: dict) -> str:
    matched = bool(data.get("matched", True))
    deficiencies = str(data.get("deficiencies") or "").strip()
    recommendations = str(data.get("recommendations") or "").strip()
    try:
        score = int(data.get("score", 0))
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


def _chat_with_images(clear: str, dirty: str, prompt: str) -> str:
    clear_image = encoding_file(clear)
    dirty_image = encoding_file(dirty)

    completion = client.chat.completions.create(
        model=AI_MODEL,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{choice_type(clear)};base64,{clear_image}",
                            "detail": "auto",
                        },
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{choice_type(dirty)};base64,{dirty_image}",
                            "detail": "auto",
                        },
                    },
                ],
            }
        ],
        max_tokens=AI_MAX_TOKENS,
        temperature=AI_TEMPERATURE,
        top_p=AI_TOP_P,
        extra_body={"enable_thinking": False},
    )

    if completion.usage is not None:
        LOGGER.info(
            "Tokens: prompt=%s completion=%s",
            completion.usage.prompt_tokens,
            completion.usage.completion_tokens,
        )

    content = completion.choices[0].message.content
    if not content:
        raise RuntimeError("Empty model response")
    return content


@CustomRetry(5, 1, APIError, APIConnectionError, APITimeoutError, ConnectionError, ValueError)
def assess_cleaning(clear: str, dirty: str) -> CleaningAssessment:
    """One VLM call: text assessment + dirt boxes on the dirty photo."""
    raw = _chat_with_images(clear, dirty, PROMPT)
    try:
        data = _extract_json(raw)
    except Exception:
        LOGGER.error("Failed to parse model JSON. Raw response:\n%s", raw[:3000])
        raise

    boxes = _parse_boxes(data.get("boxes"))
    comment = _format_comment(data)
    LOGGER.info("AI boxes=%s comment=%s", len(boxes), comment)
    return CleaningAssessment(comment=comment, boxes=boxes)




if __name__ == "__main__":
    from configuration import REPORT_FILE_PATH

    try:
        from tasks.eq_image import draw_dirt_boxes
    except ImportError:
        from eq_image import draw_dirt_boxes

    path_base = os.path.join(
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..")),
        "static",
    )
    path_for_raw_report = os.path.join(path_base, "raw_report")
    path_for_flat = os.path.join(path_base, "flat")
    path_for_report = REPORT_FILE_PATH
    os.makedirs(path_for_report, exist_ok=True)

    photos = [
        (
            os.path.join(path_for_flat, "clear_flat_1.png"),
            os.path.join(path_for_raw_report, "dirty_flat_1.png"),
        ),
        (
            os.path.join(path_for_flat, "clear_flat_2.png"),
            os.path.join(path_for_raw_report, "dirty_flat_2.png"),
        ),
        (
            os.path.join(path_for_flat, "clear_flat_3.png"),
            os.path.join(path_for_raw_report, "dirty_flat_3.png"),
        ),
    ]

    from PIL import Image

    print(f"Using {AI_MODEL} @ {AI_API_BASE}")
    for clear_path, dirty_path in photos:
        result = assess_cleaning(clear_path, dirty_path)
        out_name = draw_dirt_boxes(dirty_path, result.boxes)
        out_path = os.path.join(path_for_report, out_name)

        print(result.comment)
        print(f"boxes ({len(result.boxes)}): {result.boxes}")
        print(f"saved: {out_path}")

        try:
            Image.open(out_path).show()
        except OSError as exc:
            print(f"cannot open preview: {exc}")
        print("---")
